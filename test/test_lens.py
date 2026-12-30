"""Tests for lens.py. Run: python -m unittest discover -s test"""
import contextlib
import io
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "author-lens" / "scripts"))
import lens  # noqa: E402

FILLER = "Rivers carry small stones slowly toward the wide and patient sea. " * 20
SENTENCE = "a careful person counts the days that remain before promising any of them away to strangers"

SKILL = """---
name: {name}
description: Looks at a situation through an invented author's ideas.
---

# Advisor

Not written or approved by the author. Start with P1.
"""
PRINCIPLES = """# Principles

Rights: in copyright

| Situation | Lead | Opponent |
|---|---|---|
| Too busy | P1 | P2 |

**P1. Guard the days.** Decide what your time is for before others do.
- Use: a full calendar.
- Misleads: duties to people who depend on you.
- Opponent: P2. Source: AB ch. 1.

**P2. Be useful.** Time kept only for yourself goes stale.
- Use: long retreats.
- Misleads: an excuse to say yes to everyone.
- Opponent: P1. Source: AB ch. 2.

## Known contradictions

- None found.

## Limits of the source

- Invented.

## Coverage

Read in full.
"""


def epub(path, pages, ncx=None, encrypted=None):
    items = "".join(f'<item id="p{i}" href="p{i}.xhtml" media-type="application/xhtml+xml"/>' for i in range(len(pages)))
    spine = "".join(f'<itemref idref="p{i}"/>' for i in range(len(pages)))
    if ncx:
        items += '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>'
    with zipfile.ZipFile(path, "w") as book:
        book.writestr("META-INF/container.xml", '<container><rootfiles><rootfile full-path="O/b.opf"/></rootfiles></container>')
        book.writestr("O/b.opf", f"<package><manifest>{items}</manifest><spine>{spine}</spine></package>")
        for i, page in enumerate(pages):
            book.writestr(f"O/p{i}.xhtml", f"<html><head><title>x</title></head><body>{page}</body></html>")
        if ncx:
            book.writestr("O/toc.ncx", f"<ncx><navMap>{ncx}</navMap></ncx>")
        if encrypted:
            book.writestr("META-INF/encryption.xml", f'<encryption><CipherReference URI="{encrypted}"/></encryption>')


def point(title, target, inner=""):
    return f'<navPoint><navLabel><text>{title}</text></navLabel><content src="{target}"/>{inner}</navPoint>'


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = lens.main([str(a) for a in args])
    return code, out.getvalue() + err.getvalue()


class Extract(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def titles(self, book):
        code, text = run("extract", book, "--out", self.folder / "out")
        self.assertEqual(code, 0, text)
        rows = (self.folder / "out" / "index.md").read_text(encoding="utf-8").split("\n")[6:]
        return [row.split(" | ")[1] for row in rows if row]

    def test_headings(self):
        book = self.folder / "b.epub"
        epub(book, [f"<h1>Chapter {n}</h1><p>{FILLER}</p>" for n in range(1, 6)])
        self.assertEqual(self.titles(book), [f"Chapter {n}" for n in range(1, 6)])

    def test_contents_table_when_titles_are_plain_paragraphs(self):
        book = self.folder / "b.epub"
        pages = [f'<p>{FILLER}</p><p id="a{n}">T</p><p>{FILLER}</p>' for n in range(3)]
        epub(book, pages, "".join(point(f"One {n}", f"p{n}.xhtml") + point(f"Two {n}", f"p{n}.xhtml#a{n}") for n in range(3)))
        self.assertEqual(self.titles(book), ["One 0", "Two 0", "One 1", "Two 1", "One 2", "Two 2"])

    def test_file_per_section_when_nothing_else_helps(self):
        book = self.folder / "b.epub"
        epub(book, [f"<p>{FILLER}</p>"] * 5)
        self.assertEqual(self.titles(book), [f"Part {n}" for n in range(1, 6)])

    def test_long_part_is_split_further(self):
        long = "<h1>Part {0}</h1>" + "".join(f"<h2>Topic {n}</h2><p>{FILLER * 30}</p>" for n in range(4))
        book = self.folder / "b.epub"
        epub(book, [long.format(n) if n == 1 else f"<h1>Part {n}</h1><p>{FILLER}</p>" for n in range(4)])
        titles = self.titles(book)
        self.assertEqual(len(titles), 7)
        self.assertIn("Part 1: Topic 2", titles)

    def test_nothing_is_lost(self):
        book = self.folder / "b.txt"
        book.write_text("\n".join(f"CHAPTER {n}\n{FILLER} marker{n}" for n in range(6)), encoding="utf-8")
        self.titles(book)
        text = " ".join(p.read_text(encoding="utf-8") for p in (self.folder / "out").glob("*.txt"))
        for n in range(6):
            self.assertIn(f"marker{n}", text)
        self.assertNotIn("\x00", text)

    def test_title_under_a_chapter_number(self):
        book = self.folder / "b.md"
        book.write_text("".join(f"# CHAPTER {n}\n\n{title}\n\n{FILLER}\n" for n, title in
                                (("I", "HOW TO BEGIN"), ("II", "Plain first words"), ("III", "HOW TO END"), ("IV", "LAST"))), encoding="utf-8")
        self.assertEqual(run("extract", book, "--out", self.folder / "out")[0], 0)
        index = (self.folder / "out" / "index.md").read_text(encoding="utf-8")
        self.assertIn("CHAPTER I: HOW TO BEGIN", index)
        self.assertIn("| CHAPTER II |", index)

    def test_long_file_name_keeps_both_ends(self):
        book = self.folder / "b.md"
        titles = [f"CHAPTER {n} BANKING LAW MEDICINE DENTISTRY PHARMACY CIVIL SERVICE AND WORK {end}"
                  for n, end in (("XX", "ONE"), ("XXI", "TWO"), ("XXII", "THREE"), ("XXIII", "FOUR"))]
        book.write_text("".join(f"# {title}\n\n{FILLER}\n" for title in titles), encoding="utf-8")
        self.assertEqual(self.titles(book), titles)
        names = sorted(p.name for p in (self.folder / "out").glob("*.txt"))
        self.assertTrue(names[0].startswith("01-chapter-xx-banking-"), names[0])
        self.assertTrue(names[0].endswith("-one.txt"), names[0])
        self.assertLess(max(map(len, names)), 60)

    def test_gutenberg_licence_is_left_out(self):
        book = self.folder / "b.txt"
        book.write_text("About the site\n*** START OF THE PROJECT GUTENBERG EBOOK X ***\n" + FILLER
                        + "\n*** END OF THE PROJECT GUTENBERG EBOOK X ***\nThe licence", encoding="utf-8")
        self.assertEqual(run("extract", book, "--out", self.folder / "out")[0], 0)
        text = "".join(p.read_text(encoding="utf-8") for p in (self.folder / "out").glob("*.txt"))
        self.assertIn("patient sea", text)
        self.assertNotIn("About the site", text)
        self.assertNotIn("licence", text)

    def test_old_cyrillic_encoding(self):
        book = self.folder / "b.txt"
        book.write_bytes(("Глава первая\n" + "Это длинная строка русского текста. " * 60).encode("cp1251"))
        self.titles(book)
        text = " ".join(p.read_text(encoding="utf-8") for p in (self.folder / "out").glob("*.txt"))
        self.assertIn("русского текста", text)

    def test_copy_protection_stops(self):
        book = self.folder / "b.epub"
        epub(book, [f"<p>{FILLER}</p>"], encrypted="O/p0.xhtml")
        code, text = run("extract", book, "--out", self.folder / "out")
        self.assertEqual(code, 2)
        self.assertIn("copy-protected", text)

    def test_damaged_file_and_used_folder(self):
        book = self.folder / "b.epub"
        book.write_bytes(b"not a zip")
        self.assertEqual(run("extract", book, "--out", self.folder / "out")[0], 2)
        text = self.folder / "b.txt"
        text.write_text(FILLER, encoding="utf-8")
        self.assertEqual(run("extract", text, "--out", self.folder)[0], 2)


class Check(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.advisor = Path(self.temp.name) / "test-advisor"
        self.source = Path(self.temp.name) / "work"
        self.source.mkdir()
        (self.source / "01.txt").write_text(f"{FILLER} {SENTENCE.capitalize()}. {FILLER}", encoding="utf-8")
        self.write()

    def write(self, skill=SKILL, principles=PRINCIPLES):
        (self.advisor / "references").mkdir(parents=True, exist_ok=True)
        (self.advisor / "SKILL.md").write_text(skill.format(name="test-advisor"), encoding="utf-8")
        (self.advisor / "references" / "principles.md").write_text(principles, encoding="utf-8")

    def problems(self, *extra):
        code, text = run("check", self.advisor, "--source", self.source, *extra)
        self.assertEqual(code, 1 if text.strip() != "ok" else 0)
        return text

    def test_good_advisor_passes(self):
        self.assertEqual(self.problems("--public").strip(), "ok")
        self.write(skill=SKILL.replace("Not written or approved by the author.", "It has no author endorsement."))
        self.assertEqual(self.problems("--public").strip(), "ok")

    def test_posts_without_books(self):
        (self.source / "01.txt").unlink()
        (self.source / "post.HTML").write_text(
            "<article><p>Learning by <em>doing</em> helps.</p></article>"
            "<script>words from a script</script>", encoding="utf-8")
        self.write(principles=PRINCIPLES.replace("Decide what", 'In her words: "Learning by doing helps". Decide what'))
        self.assertEqual(self.problems("--public").strip(), "ok")
        self.write(principles=PRINCIPLES.replace("Decide what", 'In her words: "words from a script". Decide what'))
        self.assertIn("quote is not in", self.problems("--public"))

    def test_mixed_sources_catch_copied_posts(self):
        posts = self.source / "posts"
        posts.mkdir()
        sentence = "The best day to try a new route is when you have plenty of time"
        self.write(principles=PRINCIPLES.replace("Decide what", f"{sentence}. Decide what"))
        for extension in (".md", ".markdown", ".html"):
            with self.subTest(extension=extension):
                post = posts / ("essay" + extension)
                post.write_text(sentence, encoding="utf-8")
                self.assertIn("same words as", self.problems("--public"))
                post.unlink()

    def test_empty_post_and_generated_index_do_not_pass(self):
        (self.source / "01.txt").unlink()
        (self.source / "index.md").write_text("# A book\n| File | Title | Words |\n", encoding="utf-8")
        (self.source / "post.html").write_text("<script>tracking()</script>", encoding="utf-8")
        self.assertIn("no extracted text", self.problems("--public"))

    def test_public_rejects_raw_pages_and_private_links(self):
        self.write(principles=PRINCIPLES.replace("AB ch. 1", "https://example.org/a?token=sample"))
        (self.advisor / "references" / "post.html").write_text("<p>A post</p>", encoding="utf-8")
        report = self.problems("--public")
        self.assertIn("possibly private link", report)
        self.assertNotIn("token=sample", report)
        self.assertIn("post.html", report)
        self.assertEqual(self.problems().strip(), "ok")

    def test_copied_text(self):
        self.write(principles=PRINCIPLES.replace("Decide what", f"{SENTENCE.replace(' that', ', that')}. Decide what"))
        self.assertIn("same words as the book", self.problems())

    def test_short_quote_is_fine(self):
        self.write(principles=PRINCIPLES.replace("Decide what", "\"Counts the days that remain\". Decide what"))
        self.assertEqual(self.problems().strip(), "ok")

    def test_quote_must_be_in_the_book(self):
        self.write(principles=PRINCIPLES.replace("Decide what", 'In her words: "Counts the days, that remain". Decide what'))
        self.assertEqual(self.problems().strip(), "ok")
        self.write(principles=PRINCIPLES.replace("Decide what", 'In her words: "counts the hours that remain". Decide what'))
        self.assertIn("quote is not in the book", self.problems())

    def test_quote_length_depends_on_rights(self):
        quoted = PRINCIPLES.replace("Decide what", f'In his words: "{SENTENCE}". Decide what')
        self.write(principles=quoted)
        self.assertIn("quote has 16 words, 11 allowed", self.problems())
        self.write(principles=quoted.replace("Rights: in copyright", "Rights: public domain, printed in 1889"))
        self.assertEqual(self.problems().strip(), "ok")
        # Outside a marked quote the same words are still a copy.
        self.write(principles=quoted.replace("Rights: in copyright", "Rights: public domain").replace("In his words: ", ""))
        self.assertIn("same words as the book", self.problems())

    def test_quote_with_a_cut(self):
        good = PRINCIPLES.replace("Decide what", 'In their words: “a careful person ... the days that remain”. Decide what')
        self.write(principles=good)
        self.assertEqual(self.problems().strip(), "ok")
        self.write(principles=good.replace("a careful person ... the days that remain", "the days that remain ... a careful person"))
        self.assertIn("quote is not in the book", self.problems())

    def test_rights_line_is_needed(self):
        self.write(principles=PRINCIPLES.replace("Rights: in copyright\n", ""))
        self.assertIn("no 'Rights:' line", self.problems())

    def test_long_title_in_sources_is_fine(self):
        self.write(principles=PRINCIPLES.replace("# Principles\n", f"# Principles\n\nSources: **AB** = *{SENTENCE}*\n"))
        self.assertEqual(self.problems().strip(), "ok")

    def test_missing_parts(self):
        broken = PRINCIPLES.replace("- Misleads: duties to people who depend on you.\n", "").replace("## Coverage", "## Notes")
        text = self.write(principles=broken.replace("| P1 | P2 |", "| P1 | P9 |")) or self.problems()
        self.assertIn("P1 has no 'Misleads:'", text)
        self.assertIn("no coverage note", text)
        self.assertIn("not defined: P9", text)

    def test_own_opponent(self):
        self.write(principles=PRINCIPLES.replace("Opponent: P1", "Opponent: P2"))
        self.assertIn("P2 is its own opponent", self.problems())

    def test_public_finds_private_things(self):
        for private in (r"C:\notes\me.md", "/Users/ann/notes", "ann@example.com"):
            self.write(skill=SKILL + private)
            self.assertNotIn("SKILL.md:", self.problems())
            self.assertIn("SKILL.md:9:", self.problems("--public"))
        self.write(skill=SKILL.replace("Not written or approved by the author.", ""))
        (self.advisor / "references" / "local.md").write_text("mine", encoding="utf-8")
        text = self.problems("--public")
        self.assertIn("local.md is private", text)
        self.assertIn("does not say that the author", text)

    def test_public_needs_source(self):
        self.assertIn("needs --source", run("check", self.advisor, "--public")[1])


class CheckBookAdvisor(unittest.TestCase):
    SKILL = """---
name: test-advisor
description: Says what an invented author holds.
---

# Advisor

Not written or approved by the author.

Rights: public domain, printed in 1889

## Contents

| File | Chapter | Helps with |
|---|---|---|
| `01-one.txt` | I | rivers |

## Contradictions

- None.

## When this lens must not decide

- Law.

## Coverage

All of it.
"""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.advisor = Path(self.temp.name) / "test-advisor"
        self.book = self.advisor / "references" / "book"
        self.book.mkdir(parents=True)
        (self.book / "01-one.txt").write_text(FILLER, encoding="utf-8")
        self.write(self.SKILL)

    def write(self, text):
        (self.advisor / "SKILL.md").write_text(text, encoding="utf-8")

    def problems(self, *extra):
        return run("check", self.advisor, *extra)[1]

    def test_good_one_passes(self):
        self.assertEqual(self.problems("--public").strip(), "ok")

    def test_text_in_a_private_folder(self):
        outside = Path(self.temp.name) / "my books" / "one"
        outside.parent.mkdir()
        self.book.rename(outside)
        self.assertIn("no 'Book text:' line", self.problems())
        (self.advisor / "references" / "local.md").write_text(f"Book text: {outside}\n", encoding="utf-8")
        self.assertEqual(self.problems().strip(), "ok")
        self.assertIn("local.md is private", self.problems("--public"))

    def test_contents_table_must_match_the_files(self):
        (self.book / "02-two.txt").write_text(FILLER * 4, encoding="utf-8")
        self.assertIn("02-two.txt is missing from the contents table", self.problems())
        self.write(self.SKILL.replace("01-one.txt", "09-nine.txt"))
        self.assertIn("09-nine.txt is in the contents table but not in the book folder", self.problems())

    def test_index_needs_no_row(self):
        (self.book / "02-index.txt").write_text(FILLER * 4, encoding="utf-8")
        self.assertEqual(self.problems().strip(), "ok")

    def test_quotes_about_the_book_must_be_in_it(self):
        self.write(self.SKILL.replace("- None.", '- He says "small stones slowly toward the wide" sea.'))
        self.assertEqual(self.problems().strip(), "ok")
        self.write(self.SKILL.replace("- None.", '- He says "large stones quickly toward the narrow" sea.'))
        self.assertIn("quote is not in the book", self.problems())
        self.write(self.SKILL.replace("- Law.", '- Law. Say "this is not for the book to decide".'))
        self.assertEqual(self.problems().strip(), "ok")

    def test_book_in_copyright_is_not_public(self):
        self.write(self.SKILL.replace("public domain, printed in 1889", "in copyright"))
        self.assertEqual(self.problems().strip(), "ok")
        self.assertIn("does not say that it is in the public domain", self.problems("--public"))

    def test_open_places_and_missing_parts(self):
        self.write(self.SKILL.replace("| rivers |", "| <situations> |").replace("## Contradictions", "## Other"))
        text = self.problems()
        self.assertIn("not filled in: <situations>", text)
        self.assertIn("no contradictions", text)


if __name__ == "__main__":
    unittest.main()
