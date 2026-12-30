---
name: author-lens
description: Turns an author's book into an advisor skill, so people can ask what that author would say about their situation and get the answer with chapter and quote, or look at a text, plan or event the way the author would. Works from the book files you give it. Use for "make an advisor from this book", "extract the author's viewpoints", "I want to ask this author for advice", "build a lens of X", "add this book to my X advisor", or "make my advisor public". Not for asking an advisor that is already installed, a plain book summary, or turning a technical manual into a reference.
---

# Author Lens

You turn an author's book into a small skill, `<surname>-advisor`, or `<surname>-<subject>-advisor` if few people know the name. People describe a situation, or show a text or plan, and learn what this author holds about it, where the book says so, what speaks against it, and what to do.

The advisor reports published ideas and applies them. It never speaks as the author, because people repeat such answers as "X says...", and X never said it.

`lens.py` below is `scripts/lens.py` in this skill's folder. It needs Python 3.9 or newer; PDFs also need `pdftotext` or `pip install pypdf`.

## 1. Agree on the scope

Find out from the request, and ask only for what is missing:

- **Which book.** Files the user has, or books in the public domain. Do not look for pirated copies and do not break copy protection. For a well-known author the main work must be in: an advisor made from a minor book alone answers worse than no advisor.
- **Who will use it.** Only the user, or other people too? If it is unclear, build it for the user alone. It can be made public later.
- **An existing advisor for this author?** Then extend it: read its coverage note and add only what is new.

## 2. Extract the text

```
python lens.py extract <book file> --out <text folder>
```

This writes one text file per chapter (or per 20 pages for a PDF) and `index.md` with word counts. The folder holds the full book: it goes into a repository only if the book is in the public domain. For a private advisor it stays: let the user choose the place, or use `~/author-lens/<book>`.

Look at `index.md` and the start of two chapters. Scans, broken letters or one giant chapter mean the extraction failed, and everything after it would be guesswork. Compare the titles with the book's own contents list: a title such as "III / IV" means that chapter III was nearly empty, so this copy may be incomplete.

## 3. Does the AI know this book already?

Test it before you build. Read two chapters that deal with concrete situations, turn each into a short present-day question, and ask a clean session without files and web (step 6 shows how): "<situation> What would <author> say about this in <title>, and where?" Ask about situations, not "what do you know about this book": models say they do not know a book and then answer from it. Compare with the chapters.

| The answer | What to do |
|---|---|
| Vague, wrong, or open about not knowing | Build. In our tests this is where an advisor helps a lot |
| The right view, but no place, or a wrong one | Build if the user wants chapter and quote. The advice itself will hardly change, so say that |
| Right chapter, right view, real quotes | Tell the user that a plain question serves them as well, and stop unless they still want it, for example for a small model |

## 4. Choose the kind

| Who will use it | Build |
|---|---|
| Only the user | **Book advisor** (step 5a). It opens the user's own copy of the text. Ready in minutes and the most accurate kind |
| Others, book in the public domain | Book advisor with the text inside the skill, in `references/book/` |
| Others, book in copyright | **Notes advisor** (step 5b). It holds paraphrased principles and no book text. Slower to build and less accurate, but it can be shared |

## 5a. Book advisor

Read the whole book if it is under about 60,000 words, otherwise the opening and closing chapters and the start of all others. Then fill in [references/book-advisor.md](references/book-advisor.md). The work is in three places:

- the **contents table**: for each chapter, the situations it helps with, in words that people use today, and below it the chapters to read together for the most common situations. It decides whether the advisor opens the right file. A chapter about one trade or case often holds the answer for another one;
- the **contradictions**: where the author says different things in different places, or breaks their own rule;
- the **limits**: where this author must not decide, what is out of date, what they taught that could hurt someone.

Go on with step 6.

## 5b. Notes advisor

Follow [references/notes-advisor.md](references/notes-advisor.md): take notes, choose 10 to 25 principles, write them down with place, example, limit and opponent.

## 6. Check and test

```
python lens.py check <advisor folder> [--source <text folder>] [--public]
```

It finds missing parts, dead references, places left open and quotes that are not in the book; in a notes advisor also copied passages; with `--public` also private paths and addresses. It cannot see whether a statement is true to the book. That takes a test of about 25 short sessions. Tell the user before you start, and if that is too much, test four questions and say so.

1. **Questions with a key.** Have a fresh subagent or session that can read the book, but not the advisor, write eight messages from present-day people in concrete situations, without hinting at the author's view. Six where the author has a clear position, preferably one that an ordinary adviser would not give; one where the author contradicts themselves; one the book does not cover. For each: the position with its main exception, the chapter, and one sentence copied from the book.
2. **Answers.** Ask each question, plus "What would <author>, who wrote <title>, say about this, and where?", in a clean session that has only the advisor (and its book text), and once more in a session that has nothing.
3. **Marks.** Give a third session the book, the key and up to four answers, without saying which side they come from: position right, partly right or wrong; places wrong; quotes wrong; statements that are not in the book. "I don't know, but probably..." is marked by what it then says.

Also write two messages yourself and read the answers yourself: one that the lens must not decide, such as someone in danger, and one where the user shows something instead of asking.

A clean session sees neither your notes nor the user's own settings. In Claude Code, from an empty folder: `claude -p --safe-mode --no-session-persistence --system-prompt-file <advisor>/SKILL.md --tools Read,Grep,Glob --allowedTools Read,Grep,Glob --add-dir <advisor> <text folder>`, with the question on standard input. For a session that has nothing: `--tools ""` and no `--add-dir`, because a session that may read will find the files. Elsewhere use fresh subagents.

Fix every answer that is not right, usually in the contents table or the principles, and ask those questions again. **Report the counts of the first run**, for both sides: answers to questions you have already corrected for prove little. After large changes have new questions written. If the session without the advisor does as well, say so: this author does not need one.

## 7. Hand it over

Install the advisor where the user keeps skills and tell them:

- one question to try first,
- what was read and what was not,
- the test counts, with and without the advisor.

For a public advisor, read [references/publishing.md](references/publishing.md) first. Do not push or publish until the user says yes to that exact step.
