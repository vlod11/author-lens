#!/usr/bin/env python3
"""Helper for the author-lens skill.

  lens.py extract <book> --out <folder>            book file -> one text file per chapter + index.md
  lens.py check <advisor> [--source <folder>] [--public]

Standard library only. PDFs need `pdftotext` on PATH or the pypdf package.
MOBI, AZW3 and DOCX need Calibre's `ebook-convert` on PATH.
"""
import argparse
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree

COPY_WORDS = 12          # a shared run this long counts as copied
QUOTE_WORDS = 60         # longest quote from a book in the public domain
MIN_SECTION_WORDS = 150  # shorter sections are joined to the next one
MAX_SECTION_WORDS = 15000 # longer ones are split further if the book allows it
PDF_PAGES = 20
HTML_EXTENSIONS = {".html", ".htm", ".xhtml"}
MARK = "\x00H"           # marks a heading line while splitting


class LensError(Exception):
    pass


# ---------- extract ----------

class _Text(HTMLParser):
    BLOCK = {"p", "div", "br", "li", "tr", "blockquote", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6"}
    SKIP = {"script", "style", "head", "svg"}

    def __init__(self, contents=None):
        """`contents` maps element ids to (level, title). When given, it replaces the page's own headings."""
        super().__init__(convert_charrefs=True)
        self.contents = contents
        self.out, self.skip, self.heading = [], 0, None

    def handle_starttag(self, tag, attrs):
        if self.contents:
            level, title = self.contents.pop(dict(attrs).get("id"), (0, ""))
            if level:
                self.out.append(f"\n{MARK}{level} {title}\n")
        if tag in self.SKIP:
            self.skip += 1
        elif tag in ("h1", "h2", "h3") and self.contents is None:
            self.heading = (int(tag[1]), [])
        elif tag in self.BLOCK:
            if self.heading:
                self.heading[1].append(" ")
            else:
                self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in ("h1", "h2", "h3") and self.heading:
            level, parts = self.heading
            title = " ".join("".join(parts).split())
            self.heading = None
            if title:
                self.out.append(f"\n{MARK}{level} {title}\n")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if self.skip:
            return
        (self.heading[1] if self.heading else self.out).append(re.sub(r"\s+", " ", data))


def html_to_text(html, contents=None):
    parser = _Text(contents)
    parser.feed(html)
    parser.close()
    return "".join(parser.out)


def _decode(data):
    for encoding in ("utf-8-sig", "cp1251" if _looks_cyrillic(data) else "cp1252"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", "replace")


def _looks_cyrillic(data):
    sample = data[:20000]
    return sum(b >= 0xC0 for b in sample) > len(sample) * 0.3


def _local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _contents(book, opf, base, names):
    """Read the table of contents: {file: {element id or None: (level, title)}}."""
    found = {}

    def add(folder, target, level, title):
        file, _, anchor = unquote(target or "").partition("#")
        title = " ".join(title.split())
        if file and title:
            entries = found.setdefault(posixpath.normpath(posixpath.join(folder, file)), {})
            entries.setdefault(anchor or None, (min(level, 3), title))

    def walk_ncx(node, folder, level):
        for point in (e for e in node if _local(e.tag) == "navPoint"):
            title = next(("".join(e.itertext()) for e in point if _local(e.tag) == "navLabel"), "")
            target = next((e.get("src") for e in point if _local(e.tag) == "content"), "")
            add(folder, target, level, title)
            walk_ncx(point, folder, level + 1)

    def walk_nav(node, folder, level):
        for child in node:
            tag = _local(child.tag)
            if tag == "a":
                add(folder, child.get("href"), max(level, 1), "".join(child.itertext()))
            else:
                walk_nav(child, folder, level + (tag == "ol"))

    items = [e for e in opf.iter() if _local(e.tag) == "item"]
    ncx = [e for e in items if e.get("media-type") == "application/x-dtbncx+xml"]
    nav = [e for e in items if "nav" in (e.get("properties") or "").split()]
    for item in ncx + nav:
        name = posixpath.normpath(posixpath.join(base, unquote(item.get("href", ""))))
        if found or name not in names:
            continue
        try:
            root = ElementTree.fromstring(book.read(name))
        except ElementTree.ParseError:
            continue
        for node in root.iter():
            if _local(node.tag) == "navMap":
                walk_ncx(node, posixpath.dirname(name), 1)
            elif _local(node.tag) == "nav" and "toc" in " ".join(node.attrib.values()):
                walk_nav(node, posixpath.dirname(name), 0)
    return found


def read_epub(path):
    with zipfile.ZipFile(path) as book:
        names = set(book.namelist())
        container = ElementTree.fromstring(book.read("META-INF/container.xml"))
        opf_path = next(e.get("full-path") for e in container.iter() if _local(e.tag) == "rootfile")
        opf = ElementTree.fromstring(book.read(opf_path))
        base = posixpath.dirname(opf_path)
        manifest = {e.get("id"): e for e in opf.iter() if _local(e.tag) == "item"}
        spine = [e.get("idref") for e in opf.iter() if _local(e.tag) == "itemref"]
        locked = set()
        if "META-INF/encryption.xml" in names:
            encryption = ElementTree.fromstring(book.read("META-INF/encryption.xml"))
            locked = {unquote(e.get("URI", "")) for e in encryption.iter() if _local(e.tag) == "CipherReference"}
        pages = []
        for idref in spine:
            item = manifest.get(idref)
            if item is None or "html" not in (item.get("media-type") or ""):
                continue
            name = posixpath.normpath(posixpath.join(base, unquote(item.get("href", ""))))
            if name in locked:
                raise LensError("This EPUB is copy-protected. Use a copy without protection.")
            if name in names:
                pages.append((name, _decode(book.read(name))))
        by_heading = "\n".join(html_to_text(html) for _, html in pages)
        contents = _contents(book, opf, base, names)
    # The book's own table of contents is the best guide. Many books style chapter titles
    # as plain paragraphs, so headings are the second choice and one section per file the last.
    parts = []
    for name, html in pages:
        entries = dict(contents.get(name, {}))
        level, title = entries.pop(None, (0, ""))
        start = f"\n{MARK}{level} {title}\n" if level else ""
        parts.append(start + html_to_text(html, entries))
    by_contents = "\n".join(parts)
    by_file = "\n".join(f"\n{MARK}1 Part {n}\n" + html_to_text(html, {}) for n, (_, html) in enumerate(pages, 1))
    choices = [by_contents, by_heading, by_file]
    return next((c for c in choices if len(split_sections(c)) >= 4), max(choices, key=lambda c: len(split_sections(c))))


def read_fb2(path):
    root = ElementTree.fromstring(Path(path).read_bytes())
    out = []

    def walk(node, depth):
        tag = _local(node.tag)
        if tag in ("binary", "description"):
            return
        if tag == "title":
            out.append(f"\n{MARK}{min(max(depth, 1), 3)} {' '.join(''.join(node.itertext()).split())}\n")
        elif tag in ("p", "v", "subtitle", "text-author"):
            out.append(" ".join("".join(node.itertext()).split()) + "\n")
        else:
            for child in node:
                walk(child, depth + (tag == "section"))

    walk(root, 0)
    return "".join(out)


def read_pdf(path):
    if shutil.which("pdftotext"):
        run = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], capture_output=True)
        if run.returncode:
            raise LensError("pdftotext failed: " + run.stderr.decode("utf-8", "replace").strip())
        pages = run.stdout.decode("utf-8", "replace").split("\f")
        if pages and not pages[-1].strip():
            pages.pop()
    else:
        try:
            from pypdf import PdfReader
        except ImportError:
            raise LensError("PDFs need `pdftotext` (Poppler) or `pip install pypdf`.")
        pages = [page.extract_text() or "" for page in PdfReader(str(path)).pages]
    if len(" ".join(pages).split()) < 40 * max(1, len(pages)):
        print("warning: very little text per page. This may be a scan that needs OCR first.", file=sys.stderr)
    out = []
    for start in range(0, len(pages), PDF_PAGES):
        chunk = pages[start:start + PDF_PAGES]
        out.append(f"\n{MARK}1 Pages {start + 1}-{start + len(chunk)}\n")
        out += [f"\n[p. {start + i + 1}]\n{text}\n" for i, text in enumerate(chunk)]
    return "".join(out)


def read_plain(path):
    text = _decode(Path(path).read_bytes())
    if re.search(r"(?m)^#{1,3} \S", text):
        return re.sub(r"(?m)^(#{1,3}) (.+)$", lambda m: f"{MARK}{len(m[1])} {m[2].strip()}", text)
    return re.sub(r"(?m)^((?:CHAPTER|Chapter|BOOK|PART|ГЛАВА|Глава|РОЗДІЛ|Розділ|KAPITOLA|Kapitola)\b.{0,80})$",
                  lambda m: f"{MARK}1 {m[1].strip()}", text)


def read_book(path):
    kind = path.suffix.lower()
    if kind == ".epub":
        return read_epub(path)
    if kind == ".fb2":
        return read_fb2(path)
    if kind == ".pdf":
        return read_pdf(path)
    if kind in HTML_EXTENSIONS:
        return html_to_text(_decode(path.read_bytes()))
    if kind in (".txt", ".md", ".markdown"):
        return read_plain(path)
    converter = shutil.which("ebook-convert")
    if not converter:
        raise LensError(f"{kind or 'This file'} needs Calibre (`ebook-convert`). Or convert it to EPUB first.")
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / "book.epub"
        run = subprocess.run([converter, str(path), str(target)], capture_output=True)
        if run.returncode or not target.exists():
            raise LensError("Calibre could not convert this file. It may be copy-protected.")
        return read_epub(target)


def _split_at(text, level):
    """Split at headings of this level or higher; short sections join the next one. Deeper marks stay."""
    sections, title, body = [], "Start", []
    for line in text.split("\n"):
        if line.startswith(MARK) and int(line[len(MARK)]) <= level:
            sections.append((title, "\n".join(body)))
            title, body = line[len(MARK) + 2:], []
        else:
            body.append(line)
    sections.append((title, "\n".join(body)))
    if len(sections) > 1 and not sections[0][1].strip():
        sections.pop(0)
    joined, held = [], None
    for name, content in sections:
        if held:
            name, content, held = f"{held[0]} / {name}", held[1] + "\n" + content, None
        if len(content.split()) < MIN_SECTION_WORDS:
            held = (name, content)
        else:
            joined.append((name, content))
    if held and held[1].strip():
        if joined:
            joined[-1] = (joined[-1][0], joined[-1][1] + "\n" + held[1])
        else:
            joined.append(held)
    return joined


def split_sections(text):
    """Use the highest heading level that gives at least four sections, and go deeper where one is too long."""
    level, sections = 1, []
    for level in (1, 2, 3):
        sections = _split_at(text, level)
        if len(sections) >= 4:
            break
    result = []
    for title, body in sections:
        parts, deeper = [(title, body)], level
        while deeper < 3 and any(len(content.split()) > MAX_SECTION_WORDS for _, content in parts):
            deeper += 1
            inner = _split_at(body, deeper)
            parts = [(title if name == "Start" else f"{title}: {name.removeprefix('Start / ')}", content)
                     for name, content in inner] or parts
        result += parts
    return [(title, re.sub(re.escape(MARK) + r"\d ", "", body)) for title, body in result]


def extract(book, out):
    if not book.is_file():
        raise LensError(f"No such file: {book}")
    if out.exists() and any(out.iterdir()):
        raise LensError(f"{out} is not empty. Use a new folder for each book.")
    text = read_book(book)
    text = re.split(r"\*\*\* ?START OF TH(?:E|IS) PROJECT GUTENBERG[^\n]*\n", text)[-1]
    text = re.split(r"\*\*\* ?END OF TH(?:E|IS) PROJECT GUTENBERG", text)[0]
    sections = split_sections(text)
    if not any(body.split() for _, body in sections):
        raise LensError("No text found. A scanned book needs OCR first.")
    out.mkdir(parents=True, exist_ok=True)
    rows, total = [], 0
    for number, (title, body) in enumerate(sections, 1):
        body = re.sub(r"\n{3,}", "\n\n", "\n".join(line.strip() for line in body.split("\n"))).strip()
        if re.search(r"(?i)(?:^|/ )(?:(?:chapter|book|part|letter|lesson) )?[ivxlc\d]+\.?$", title):
            # "CHAPTER II" says little. Many books print the real title in capitals on the next line.
            lines = (line for line in body.split("\n") if line and line.lower() not in title.lower())
            line = next(lines, "")
            if line.isupper() and len(line.split()) <= 14:
                title += ": " + line
        slug = re.sub(r"\W+", "-", title.lower()).strip("-")
        if len(slug) > 50:  # the start holds the chapter number, the end often the difference
            slug = slug[:24].rpartition("-")[0] + "-" + slug[-26:].partition("-")[2]
            slug = slug.strip("-") or slug[:50]
        name = f"{number:02d}-{slug or 'section'}.txt"
        (out / name).write_text(f"{title}\n\n{body}\n", encoding="utf-8")
        words = len(body.split())
        total += words
        rows.append(f"| {name} | {title.replace('|', '/')[:200]} | {words:,} |")
    (out / "index.md").write_text(
        f"# {book.name}\n\n{len(sections)} sections, {total:,} words. This is the full text of the book: share it only if the book is in the public domain.\n\n"
        "| File | Title | Words |\n|---|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(sections)} sections, {total:,} words -> {out / 'index.md'}")


# ---------- check ----------

def _words(text):
    return re.findall(r"\w+", re.sub(r"['’]", "", text.lower()))


def copied_runs(text, source_texts, size=COPY_WORDS):
    """Return the longest runs of `size` or more words that also stand in the source."""
    grams = set()
    for source in source_texts:
        words = _words(source)
        grams.update(hash(tuple(words[i:i + size])) for i in range(len(words) - size + 1))
    words, runs, i = _words(text), [], 0
    while i <= len(words) - size:
        end = i
        while end <= len(words) - size and hash(tuple(words[end:end + size])) in grams:
            end += 1
        if end > i:
            runs.append(" ".join(words[i:end + size - 1]))
            i = end + size - 1
        else:
            i += 1
    return runs


def _quoted(quote, book):
    """True if the quote stands in `book` (words joined by spaces). "..." may skip up to 60 words."""
    pieces = [" ".join(_words(piece)) for piece in re.split(r"\.\.\.|…", quote) if _words(piece)]
    gap = r" (?:\w+ ){0,60}"
    return bool(pieces) and re.search(" " + gap.join(map(re.escape, pieces)) + " ", book) is not None


def _front(text):
    match = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not match:
        return None
    return {k: v.strip().strip("\"'") for k, v in re.findall(r"(?m)^([\w-]+):[ \t]*(.*)$", match[1])}


PRINCIPLE = re.compile(r"(?m)^\*\*([A-Z]{1,2}\d{1,2})\. ")
ID = re.compile(r"\b[A-Z]{1,2}\d{1,2}\b")
QUOTE = re.compile(r"\b[Ii]n (?:his|her|their) words: (?:\"([^\"\n]+)\"|“([^”\n]+)”)")
PUBLIC_DOMAIN = re.compile(r"(?mi)^Rights:.*public domain")
SIDE_MATTER = re.compile(r"(?i)(?:^|-)(?:index|bibliography|glossary|contents|footnotes|licen[cs]e)\.txt$")
PRIVATE = [
    (re.compile(r"(?i)\b[a-z]:[\\/]\w|/(?:Users|home)/\w|file://"), "local path"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", re.I), "e-mail address"),
    (re.compile(r"(?i)https?://[^\s/]+@|[?&](?:access_token|token|key|api_key|sig|signature|x-amz-signature)="),
     "possibly private link"),
]


def _read_sources(folder):
    """Read local posts alongside extracted chapters. Never follow links from a post."""
    for path in sorted(folder.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        extension = path.suffix.lower()
        if extension in HTML_EXTENSIONS:
            text = html_to_text(_decode(path.read_bytes()))
            text = re.sub(rf"(?m)^{MARK}\d+ ", "", text)
        elif extension in {".txt", ".md", ".markdown"}:
            text = _decode(path.read_bytes())
            if path.name == "index.md" and "| File | Title | Words |" in text:
                continue  # Table of contents generated by extract, not a source.
        else:
            continue
        if re.search(r"\w", text):
            yield text


def _left_open(text):
    found = re.findall(r"<(?!https?:)[A-Za-z][^<>\n]{2,}>", text)
    return ", ".join(found[:3])


def _check_header(advisor, skill):
    problems = []
    front = _front(skill)
    if front is None:
        problems.append("SKILL.md: no header between --- lines")
    else:
        if front.get("name") != advisor.resolve().name:
            problems.append(f"SKILL.md: name '{front.get('name')}' is not the folder name '{advisor.resolve().name}'")
        length = len(front.get("description", ""))
        if not 1 <= length <= 1024:
            problems.append(f"SKILL.md: description has {length} characters (1 to 1024 allowed)")
        if ": " in front.get("description", "") and not re.search(r"(?m)^description:\s*[\"'>|]", skill):
            problems.append("SKILL.md: description contains ': ', which breaks the header. Reword it or put it in quotes")
    return problems


def _check_public(advisor, skill, files):
    problems = []
    for path in advisor.rglob("*"):
        if path.is_symlink():
            problems.append(f"{path.relative_to(advisor)}: review linked file before sharing")
        elif path.suffix.lower() in HTML_EXTENSIONS or path.name.lower() in {"notes.md", ".env"}:
            problems.append(f"{path.relative_to(advisor)}: leave raw pages and private files out of the public copy")
    if (advisor / "references" / "local.md").exists():
        problems.append("references/local.md is private: leave it out of the public copy")
    for file in files:
        for number, line in enumerate(file.read_text(encoding="utf-8").split("\n"), 1):
            for pattern, label in PRIVATE:
                if pattern.search(line):
                    problems.append(f"{file.relative_to(advisor).as_posix()}:{number}: {label}")
    if not re.search(r"(?i)\b(?:not (?:written|approved|endorsed|affiliated)|no author endorsement)\b", skill):
        problems.append("SKILL.md: does not say that the author did not write or approve it")
    return problems


def _check_book_advisor(advisor, skill, public, source=None):
    """An advisor without principles.md, which opens the book's text."""
    problems = _check_header(advisor, skill)
    inside, local = advisor / "references" / "book", advisor / "references" / "local.md"
    named = re.search(r"(?m)^\W*Book text:\s*`?([^`\n(]+)", local.read_text(encoding="utf-8")) if local.is_file() else None
    folder = inside if inside.is_dir() else Path(named[1].strip()).expanduser() if named else source
    if folder is None:
        return problems + ["no principles.md, no references/book/ and no 'Book text:' line in references/local.md"]
    texts = {p.name: p for p in folder.glob("*.txt")}
    if not texts:
        problems.append(f"no chapter files in {folder}")
    listed = set(re.findall(r"`([^`\n]+\.txt)`", skill))
    for name in sorted(listed - set(texts)):
        problems.append(f"SKILL.md: {name} is in the contents table but not in the book folder")
    for name in sorted(set(texts) - listed):
        if SIDE_MATTER.search(name):
            continue
        if len(texts[name].read_text(encoding="utf-8", errors="replace").split()) > 500:
            problems.append(f"SKILL.md: {name} is missing from the contents table (if it holds nothing useful, say that there)")
    for label, pattern in (("contents table", r"(?mi)^## contents"), ("contradictions", r"(?mi)^## .*contradict"),
                           ("part on what the lens must not decide", r"(?mi)^## .*not decide"),
                           ("coverage note", r"(?mi)^(?:## )?\**coverage\b"), ("'Rights:' line", r"(?mi)^Rights:")):
        if not re.search(pattern, skill):
            problems.append(f"SKILL.md: no {label}")
    # Only here are quotes always the author's. Elsewhere they may be the user's words or sample phrases.
    about = "".join(part for part in re.split(r"(?m)^(?=## )", skill)
                    if re.match(r"(?i)## .*contradict", part))
    book = [f" {' '.join(_words(p.read_text(encoding='utf-8', errors='replace')))} " for p in texts.values()]
    for quote in (a or b for a, b in re.findall(r"\"([^\"\n]+)\"|“([^”\n]+)”", about)):
        if book and len(_words(quote)) >= 4 and not any(_quoted(quote, t) for t in book):
            problems.append(f"SKILL.md: quote is not in the book: \"{quote[:160]}\"")
    if public:
        problems += _check_public(advisor, skill, [advisor / "SKILL.md"])
        if inside.is_dir() and not PUBLIC_DOMAIN.search(skill):
            problems.append("references/book/ holds the book, but the 'Rights:' line does not say that it is in the public domain")
    return problems


def check(advisor, source=None, public=False):
    problems = []
    skill_file, principles_file = advisor / "SKILL.md", advisor / "references" / "principles.md"
    if not skill_file.is_file():
        return ["missing file: SKILL.md"]
    skill = skill_file.read_text(encoding="utf-8")
    if not principles_file.is_file():
        open_places = _left_open(skill)
        if source and not any(source.rglob("*.txt")):
            return [f"no extracted text in {source}"]
        return _check_book_advisor(advisor, skill, public, source) + (
            [f"SKILL.md: text in <angle brackets> is not filled in: {open_places}"] if open_places else [])
    text = principles_file.read_text(encoding="utf-8")

    problems += _check_header(advisor, skill)
    if _left_open(skill + text):
        problems.append(f"text in <angle brackets> is not filled in: {_left_open(skill + text)}")

    marks = list(PRINCIPLE.finditer(text))
    ids = [m[1] for m in marks]
    if not ids:
        problems.append("principles.md: no principles found (expected lines like '**P1. Name.** ...')")
    for repeated in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f"principles.md: {repeated} is defined twice")
    for index, mark in enumerate(marks):
        end = marks[index + 1].start() if index + 1 < len(marks) else len(text)
        body = re.split(r"(?m)^## ", text[mark.start():end])[0]
        for label, pattern in (("Use", r"\bUse:"), ("Misleads", r"\bMisleads:"),
                               ("Opponent", r"\bOpponents?:"), ("Source", r"\bSources?:")):
            if not re.search(pattern, body):
                problems.append(f"principles.md: {mark[1]} has no '{label}:'")
        if re.search(rf"\bOpponents?:[^.\n]*\b{mark[1]}\b", body):
            problems.append(f"principles.md: {mark[1]} is its own opponent")
    prefixes = {re.sub(r"\d", "", i) for i in ids}
    for name, content in (("SKILL.md", skill), ("principles.md", text)):
        lost = {i for i in ID.findall(content) if re.sub(r"\d", "", i) in prefixes and i not in ids}
        if lost:
            problems.append(f"{name}: ids that are not defined: {', '.join(sorted(lost))}")

    if not re.search(r"(?mi)^Rights:", text):
        problems.append("principles.md: no 'Rights:' line (public domain or in copyright)")
    for label, pattern in (("limits of the source", r"(?mi)^## .*limits"),
                           ("contradictions", r"(?mi)^## .*contradict"),
                           ("coverage note", r"(?mi)^(?:## )?\**coverage\b")):
        if not re.search(pattern, text):
            problems.append(f"principles.md: no {label}")

    files = [p for p in sorted(advisor.rglob("*")) if p.is_file() and not p.is_symlink()
             and p.suffix.lower() in (".md", ".markdown", ".txt", ".json", ".yaml", ".yml")]
    if source:
        texts = list(_read_sources(source))
        if not texts:
            problems.append(f"no extracted text in {source} (expected chapters or saved HTML, Markdown or text posts)")
        most = QUOTE_WORDS if PUBLIC_DOMAIN.search(text) else COPY_WORDS - 1
        sources = [f" {' '.join(_words(t))} " for t in texts]
        for quote in (a or b for a, b in QUOTE.findall(text)):
            words = _words(quote)
            if len(words) > most:
                problems.append(f"principles.md: quote has {len(words)} words, {most} allowed: \"{quote[:160]}\"")
            if not any(_quoted(quote, t) for t in sources):
                problems.append(f"principles.md: quote is not in the book or posts: \"{quote[:160]}\"")
        for file in files:
            # A long book title in the list of sources is not copied text.
            # Marked quotes were checked above.
            content = re.sub(r"(?m)^Sources:.*$", "", file.read_text(encoding="utf-8"))
            if file == principles_file:
                content = QUOTE.sub(" | ", content)
            for run in copied_runs(content, texts):
                problems.append(f"{file.relative_to(advisor).as_posix()}: same words as the book or posts: \"{run[:160]}\"")
    if public:
        if not source:
            problems.append("--public needs --source to check for copied text")
        problems += _check_public(advisor, skill, files)
    return problems


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="lens.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("extract", help="book file to chapter text files")
    one.add_argument("book", type=Path)
    one.add_argument("--out", type=Path, required=True)
    two = commands.add_parser("check", help="check a finished advisor")
    two.add_argument("advisor", type=Path)
    two.add_argument("--source", type=Path, help="private folder of extracted chapters or saved HTML, Markdown and text posts")
    two.add_argument("--public", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "extract":
            extract(args.book, args.out)
            return 0
        if not args.advisor.is_dir():
            raise LensError(f"No such folder: {args.advisor}")
        problems = check(args.advisor, args.source, args.public)
    except (LensError, zipfile.BadZipFile, ElementTree.ParseError, KeyError, StopIteration) as error:
        print(f"error: {error or 'this file is damaged or not a real book file'}", file=sys.stderr)
        return 2
    for problem in problems:
        print("- " + problem)
    print(f"{len(problems)} problem(s)" if problems else "ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
