# author-lens

An [Agent Skill](https://agentskills.io) that turns a book into an advisor you can ask. You describe your situation, and it tells you what the author wrote about cases like yours, in which chapter, what speaks against it, and what to do next.

It is made for books your AI does **not** already know: new, specialised, old and forgotten, or not in English. For famous ones, just ask your AI. The skill checks this first and tells you.

## Example

From the included advisor, based on Charles Phelps Cushing's *If You Don't Write Fiction* (1920), a freelancer's account of his first years. Cuts are marked with [...]:

> **You:** I moved from Tulsa to Brooklyn four months ago to write features, and I've been pitching stories about the odd shops and characters I find around the city. Editors who bought from me when I lived in Oklahoma now say no to everything, usually with something nice about the writing. I'm thinking I need to get deeper into the neighborhoods and find the really hidden stuff. Is that the right move?
>
> **Advisor:** Probably not. Cushing would say you're digging in the wrong place, not failing to dig deep enough. [...]
>
> **Chapter 6** is your chapter. From Kansas City, he had sold western pieces to New York papers by post. Then he moved to New York, wrote about New York, and sold nothing for two months. Finally he sent the *Sun*'s Sunday editor a piece about a woman who ran a bird shop and begged to know what was wrong. The reply: "Well enough written ... but Miss Virginia has been done too many times before." [...]
>
> **The other side:** Cushing later made his living in New York, so the city isn't closed to you. [...]
>
> 1. Pause the Brooklyn hunt and pitch three Oklahoma stories to the editors who bought before. [...]

## Install

```sh
npx skills add vlod11/author-lens
```

Or as a Claude Code plugin:

```
/plugin marketplace add vlod11/author-lens
/plugin install author-lens@author-lens
```

Or copy the folders from `skills/` to where your agent keeps skills, for example `~/.claude/skills/` or `~/.codex/skills/`.

Then ask:

- "Make an advisor from this book: ~/books/the-canadian-girl-at-work.epub"
- "What would Cushing say about leaving my job after one good month of freelancing?"

Building needs Python 3.9 or newer. EPUB, FB2, HTML, TXT and Markdown work without anything else. PDF needs `pdftotext` or `pypdf`; MOBI, AZW3 and DOCX need [Calibre](https://calibre-ebook.com). Using a finished advisor needs nothing.

## Two kinds of advisor

| | Book advisor | Notes advisor |
|---|---|---|
| For | You, or everyone if the book is in the public domain | Sharing an advisor for a book in copyright |
| Holds | A map of the book: which chapter helps with what, contradictions, limits. It opens your copy of the text and quotes from it | 10 to 25 paraphrased principles, each with its place, example, limit and counter-argument. No book text |
| Time to build | A few minutes for a short book | About 10 minutes for a short book |
| Test (recommended) | About 10 minutes, 25 short sessions | The same |

Both say what they must not decide (law, medicine, danger and whatever is outdated or harmful in that author), and neither speaks as the author.

## Does it work?

For each book, a separate session read it and wrote questions with an answer key, and another one marked the answers against the book. "Right" means the author's real position, including its main exception.

| Right answers | AI alone | Advisor | AI with the book file |
|---|---|---|---|
| Book advisor, *The Canadian Girl at Work* (1919), 12 questions | 1 | **12** | 12 |
| The same advisor, 8 other questions | 0 | **6**, the other 2 partly right | not run |
| Notes advisor, *If You Don't Write Fiction* (1920), 12 questions | 3 | **9** | 12 |

What this also shows:

- **Handing your AI the book file works as well as a book advisor.** The advisor saves you from doing it each time, comes up when you mention the author, and warns you where the book is outdated.
- **For famous authors it helps little or not at all.** An earlier version lost all 24 blind comparisons with the AI alone, on Seneca's dialogues and a well-known business book of 1902. With the book's text at hand, Seneca still lost 10 of 12, while the business book won 9 of 12. We left both out.
- The mistakes found in the two advisors have been corrected since. The Cushing advisor has not been marked again.
- Questions, answers and marks all came from one AI model (Claude Opus 5.6), on two short books. People have not tested it yet.

## Books and rights

- Use books you own or that are in the public domain. The skill does not look for pirated copies and stops at copy protection.
- Your agent reads the book, so its text goes to your model provider.
- A private advisor points to the book text on your computer. Do not share that folder unless the book is in the public domain. Before you publish an advisor, read [publishing.md](skills/author-lens/references/publishing.md), above all for living authors.
- The example is based on the [Project Gutenberg text](https://www.gutenberg.org/ebooks/26557) of Cushing's book, which is in the public domain in the United States. It was not written, approved or checked by him.

An advisor is a way to think a choice through. It is not legal, medical or financial advice, and not therapy.

If you want an AI that talks like a famous person, [nuwa-skill](https://github.com/alchaincyf/nuwa-skill) does that.

## Tests

```sh
python -m unittest discover -s test
```

`evals/` holds cases for `claude plugin eval . --no-publish`: when the skill should load and when it should stay away.

## License

MIT, for the text and code here. It does not cover the authors' ideas or names. See [LICENSE](LICENSE).
