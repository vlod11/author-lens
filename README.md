# Author Lens

**What would someone you admire do in your situation?**

Describe a decision you're facing and name a person whose judgment you trust. Author Lens is an AI skill that finds what they've written or said about similar choices and applies it to yours. You can ask about one person or compare several.

You can start with just a question. Your AI assistant can look up public posts, essays and interviews, follow links you give it, or use a book you own.

## One decision, two perspectives

> A friend wants me to co-host a weekly podcast. I'd love the conversations, but I'd be doing all the editing. I hate editing, and Thursday is my only free evening. Should I say yes? How would Mark Manson and Derek Sivers look at this?

**I'd offer to record one episode together and leave the weekly commitment open.**

**Mark Manson** asks which difficult parts of a goal you're willing to live with. Imagine episode 20. Your friend has gone home and you still have two hours of audio to cut. Would you want that job every Thursday? [The Most Important Question of Your Life](https://markmanson.net/question)

**Derek Sivers** draws a distinction between having too few opportunities and having too many commitments. If you're trying to break into radio, a first episode could be worth a Thursday. If you're already stretched thin, even a great conversation costs you your only free night. [When to say yes](https://sive.rs/hyn)

**Try this.** Ask your friend to split the editing for the pilot. After the first episode, look at how long it took and decide whether you'd give up that much of every Thursday.

The recommendation is an interpretation of two essays. Neither writer is involved in this project.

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

## Try it

- “My friend is upset that I won't help her move again. How would Mark Manson think about what I owe her?”
- “I'm just starting out as a photographer. Should I take a job I'm lukewarm about? Use Derek Sivers's public posts.”
- “What would Paul Graham change about my team's meeting schedule? Link the essays you used.”
- “Save an advisor based on these three interviews so I can ask it about other decisions later.”

Ask in an agent that supports [Agent Skills](https://agentskills.io). To look up new sources, the agent needs web access. Offline, you can paste a passage, provide files or use the included [notes on six essays](skills/author-lens/references/public-posts.md). If the sources say too little, the skill asks for more evidence. It can't tell you anyone's private thoughts.

## How it works

The agent checks who said what, looks for exceptions and weighs the strongest reason to choose differently. The answer should tell you what fact would change the recommendation and give you a practical next step. For professional or safety decisions, use qualified help.

A one-off question needs no Python or saved advisor. If you want to reuse someone's ideas, ask the agent to build a skill from [posts and other sources](skills/author-lens/references/notes-advisor.md) or [a book](skills/author-lens/references/build-from-books.md). You can try the included [Cushing advisor](skills/cushing-freelance-advisor/SKILL.md) with “I've sold one article. Should I quit my job to freelance?”

The optional checker and book extractor use Python 3.9 or newer. EPUB, FB2, HTML, TXT and Markdown work with the standard library. PDF needs `pdftotext` or `pypdf`. MOBI, AZW3 and DOCX need [Calibre](https://calibre-ebook.com).

## Privacy and sharing

Your agent and model provider can see what you give them. The skill instructs the agent to search by public name and general topic, leave identifying details out of queries and keep personal stories out of saved advisors. The Python helper reads local files. Your agent handles web access.

Use material you have permission to read. A public post can still be copyrighted. Share your own paraphrases and links. Keep private books, source files and notes outside public repositories. See [publishing an advisor](skills/author-lens/references/publishing.md).

## What we tested

The skill includes examples for comparing two people, asking about a decision without a book and saving an advisor from posts. The Python tests check file handling, copied text and some common privacy mistakes.

<details>
<summary>Earlier experiments with books</summary>

These earlier tests measured whether an answer matched a book, including its main exception. They tell us little about the quality of a life decision or how well web search works. The same model (Claude Opus 5.6) wrote the questions, answered and graded them in separate sessions.

| Right answers | AI alone | Advisor | AI with the book file |
|---|---|---|---|
| Book advisor, *The Canadian Girl at Work* (1919), 12 questions | 1 | **12** | 12 |
| The same advisor, 8 other questions | 0 | **6**, the other 2 partly right | not run |
| Notes advisor, *If You Don't Write Fiction* (1920), 12 questions | 3 | **9** | 12 |

Giving the model the whole book also scored 12/12 on both original sets. On two better-known works, an earlier advisor lost all 24 blind comparisons against the model alone. With the texts available, the Seneca advisor lost 10 of 12 and the 1902 business book advisor won 9 of 12. Both advisors were left out. The Cushing advisor has since been corrected and hasn't been graded again.

The included example uses Charles Phelps Cushing's 1920 book *If You Don't Write Fiction*. [Project Gutenberg edition](https://www.gutenberg.org/ebooks/26557)

</details>

### Run the tests

```sh
python -m unittest discover -s test
```

`evals/` holds cases for `claude plugin eval . --no-publish`: when the skill should load and when it should stay away.

## License

MIT, for the text and code here. It does not cover the authors' ideas or names. See [LICENSE](LICENSE).
