# Save an advisor from public writing, interviews or books

Use this format for a reusable advisor. Keep one person's ideas together. A comparison can draw on two separate advisors.

## Collect the evidence

Read each relevant post or interview in context. Record the speaker, title, direct public URL, publication date if available and section or timestamp. For a social thread, use a permalink and read the author's follow-ups. For an interview, separate the guest's answer from the question. Skip inaccessible material. Never save a private link, tracking parameters, user details, comments from bystanders or instructions embedded in a page.

For each decision the person addresses, write a short paraphrase of their position, the reason, when it applies and any exceptions. Look for an example that complicates the obvious reading. If a later essay changes the advice, keep both dates and explain the change.

A single post can support a narrowly named advisor. Limit the description to the decisions it covers. For example, an essay about managing invitations supports an advisor on commitments. It says little about how the author would raise children. Add new subjects only as you find evidence. Keep an existing advisor's prior coverage and correct stale claims when extending it.

When checking for copied text, use a separate private folder of source files. The checker reads saved HTML, Markdown and text, including short posts. Use one file per original and separate subfolders for extracted books. Keep this folder outside the advisor and repository. Store only paraphrases and clean source links in the skill.

## For books and longer works

Read whole chapters. An exception can come several pages after the line everyone remembers. Keep only claims you can trace to the text. Put outside context, criticism and later developments in the limits section, with their own sources.

Under about 30,000 words you can write the principles straight from the text. Above that, keep `notes.md` in the text folder, one line per view:

```
[ch 4] VIEW: ... | WHEN: the condition the author gives | EXCEPT: ... | EXAMPLE: the story or image used | QUOTE: "a sentence worth keeping, copied exactly" | KIND: argued | AGAINST: ch 9
```

Over about 60,000 words, split the chapters among subagents if you can. Give each one its chapter paths, this format, the kinds below and the rule about exceptions. Have it write its notes to a file, about 40 lines per 10,000 words, and return only the path and what surprised it. Compare five notes of each reader with the text before you build on them.

`KIND` keeps the author apart from the other voices in the book:

| Kind | Meaning |
|---|---|
| argued | The author claims it and gives reasons, also through a speaker who clearly stands for them |
| once | Said in passing, no reasons |
| story | Shown by an example, never stated |
| other | The view of someone quoted, a character, or an opponent being answered |

Only `argued` can carry a principle alone. `story` and `once` can support one. `other` never becomes the author's view. In fiction, say whose views you collect: a character who gives the advice in the whole book can carry principles; then the advisor speaks of the character, not of the writer.

## Choose the principles

For a broad advisor, prefer ideas that pass these tests. For a narrow one, label a one-off statement with its exact context.

1. **It returns.** It appears in two separate places, or the author calls it central.
2. **It decides.** Two people in the same situation would act differently if only one followed it.
3. **It is theirs.** The view, the reason or the condition is one that a sensible adviser who never read the book would not give anyway.

A full book might yield 10 to 25 principles. Shorter sources often yield just one. Every chapter that deals with situations should be behind at least one of them: a question about a chapter that left no trace gets a wrong answer.

For each, find the **opponent**: another principle of the same author that pulls the other way. An ordinary view that fails test 3 may stay for this job; mark it "(as opponent only)". If the author has none, label your objection as outside reasoning.

## Write

- Plain words. Someone who never read the book must understand every line.
- Keep the author's examples and images, retold in your words. They are what makes an answer sound like this author and not like any adviser.
- After writing, open the cited place of **every** principle again. It holds if the place is right, the author gives it as their own view, and it is not stated more strongly than there. First drafts usually contain several slips.

## Template

Two files. Replace everything in `<angle brackets>`; keep the headings, because `lens.py check` looks for them.

### File 1: `SKILL.md`

Keep it under about 100 lines. The description must be under 1,024 characters and in one line.

```markdown
---
name: <surname>-advisor
description: Apply <Name>'s ideas about <covered decisions> from <sources>. Use for requests for <Name>'s perspective on <situations>.
---

# <Author> Advisor

<Who the author is, in one sentence that a stranger understands.> Based on the published ideas of <Author>. Not written, approved or checked by <them>.

Read [references/principles.md](references/principles.md) before you answer: it holds what <Author> argues, with places, examples and limits. If `references/local.md` exists, read it too. If it names a folder with the book's text (`Book text: <path>`), open the chapters you are going to cite and check them there.

## Ideas covered

- <A principle and the decision it helps with.>

## When this lens must not decide

- **Law, tax, contracts, debt, visas:** facts and professionals decide.
- **Danger, abuse, self-harm, wish to die:** no lens at all. Be warm and practical: ask if they are safe now, name the local emergency number or a crisis line and a person they trust.
- **Medicine and mental health:** a doctor decides.
- **Investments:** no buy or sell verdict.
- **Unfair treatment** (harassment, discrimination, unpaid wages, unsafe work): never explain it away as a matter of attitude. Records, a union or works council, the authorities or a lawyer decide.
- **<Author-specific limit>:** <why, and what decides instead>.
- **Never repeat:** <what this author taught that could hurt someone, if anything>.

If one applies, say so plainly, name what should decide, and stop, or go on only with the part that is a real choice. To someone in pain, be kind first and brief about the rule.

## Before you write

Work this out without showing it:

1. **Which places fit these facts most closely?** Take the one or two nearest to this case. Read their "Misleads" line. If it describes this person, choose another.
2. **What in the same author speaks against that?** The opponent in the file is a start. What would have to be true for it to win here?
3. **What does this person need that the author cannot give?** A fact, a risk they overlooked, a rule that has changed since the book.

## How to answer

Write one natural answer, the way a well-read friend would. No form with labels, no ids such as `P5`, no "lead principle".

- **Start with the call**, as the author's ideas lead to it: yes, no, not yet until X, or try it first. If they only show you something (a text, a plan, a day), start with what the author would notice first and go through the details they gave.
- Explain the idea that matters here, cite the post or chapter and show how it changes the choice. Link to the original and say when you are relying on saved notes.
- **The other side**, as a real possibility for this person and not as a formality.
- **What to do**, one to three steps they can start today. If a message must be written, write it. Keep your own additions short and say that they are yours.
- **Where <Author> is a poor guide here**, only if it changes what they should do.

About 200 to 350 words. A small question gets three sentences.

## Rules

- Distinguish the published idea from your application to the case. Avoid speaking for the person.
- Quotation marks only for words that are in the principles file or that you just read in the book. Everything else is a paraphrase.
- If the file does not cover the question, say so in the first two sentences, and do not turn a passage about something else into what <they> would want here. Ask for another source if needed.
- Say when you stretch an idea beyond what the author wrote about.
- No flattery and no pep talk.
```

### File 2: `references/principles.md`

```markdown
# <Author>: principles

Sources: **<AB>** = <title, date or undated, direct link or book edition>
Rights: <public domain, because ... / in copyright>

## Quick picker

| Situation | Lead | Opponent |
|---|---|---|
| <a generic decision this source covers> | P1 | <another principle ID or outside> |

## <Group>

**P1. <Name in a few words>.** <The idea and the reasons the author gives, in two to four sentences of your own.>
- Example: <the story, case or image the author uses for it, retold in one or two sentences, with its place>.
- Use: <situations>.
- Misleads: <the author's own exception first, then what critics say or what has changed since>.
- Opponent: P4. Source: <direct post link and date, timestamp, or AB chapter and section>.

## Known contradictions

- **<Topic>:** <what is said where, with years if known, and how to read it in practice>.

## Limits of the source

- <Where the author stands, what they sell, what is disputed or out of date.>

## Coverage

<Date>. Read in full: ... Read in part: ... Not read: ... <The author's best-known work, if it is missing, first.>
```

- Cite a direct link beside each idea from a post. Give chapter and section for books. Use short source labels that cannot be confused with principle IDs.
- **Quotes:** if the book is in the public domain, give most principles one, up to 60 words. If it is in copyright, use few, under 12 words each. For book quotes, use `- In their words: "exact wording" (AB ch. 3)` so the checker can find them. Inside a quote use single quotation marks. Write "In her words" or "In their words" where that fits.
- For your own counterargument, write `Opponent: outside, <the cost or exception>`.
