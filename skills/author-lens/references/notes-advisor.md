# Notes advisor: principles without the book text

For advisors that other people will use although the book is in copyright. It takes longer, and it is less accurate than an advisor that can open the book, so everything the reader should know must be in the principles.

## Take notes

Read whole chapters, not search hits. An author's exceptions usually sit two pages after the famous line, and the famous line is what you already know from training. If something you remember about the author is not in the text, it does not go in the notes. Outside knowledge has one place, the limits section: who the author was, what critics say, what has changed since. Look it up and name the source there.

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

Keep a view only if all three hold:

1. **It returns.** It appears in two separate places, or the author calls it central.
2. **It decides.** Two people in the same situation would act differently if only one followed it.
3. **It is theirs.** The view, the reason or the condition is one that a sensible adviser who never read the book would not give anyway.

Expect 10 to 25. Every chapter that deals with situations should be behind at least one of them: a question about a chapter that left no trace gets a wrong answer.

For each, find the **opponent**: another principle of the same author that pulls the other way. An ordinary view that fails test 3 may stay for this job; mark it "(as opponent only)". If the author has none, use a named critic and say so.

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
description: Answers questions from the viewpoint of <Author>'s <main books> - <the three or four questions this author keeps asking>. Says what the author wrote about a choice like this and where, what speaks against it, and what to do, or shows what the author would notice in a text, plan or event. Use when the user asks "what would <Author> say", "look at this through the <Author> lens", or <two or three situations in the words people use>. Not for <where the lens must not decide>.
---

# <Author> Advisor

<Who the author is, in one sentence that a stranger understands.> Based on the published ideas of <Author>. Not written, approved or checked by <them>.

Read [references/principles.md](references/principles.md) before you answer: it holds what <Author> argues, with places, examples and limits. If `references/local.md` exists, read it too. If it names a folder with the book's text (`Book text: <path>`), open the chapters you are going to cite and check them there.

## The worldview in <five to seven> lines

1. <The most basic belief, the one the others rest on.>
2. ...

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

1. **Which places fit these facts most closely?** Take the one or two nearest to this case, not the most famous ones. Read their "Misleads" line. If it describes this person, choose another.
2. **What in the same author speaks against that?** The opponent in the file is a start. What would have to be true for it to win here?
3. **What does this person need that the author cannot give?** A fact, a risk they overlooked, a rule that has changed since the book.

## How to answer

Write one natural answer, the way a well-read friend would. No form with labels, no ids such as `P5`, no "lead principle".

- **Start with the call**, as the author's ideas lead to it: yes, no, not yet until X, or try it first. If they only show you something (a text, a plan, a day), start with what the author would notice first and go through the details they gave.
- **Then what <Author> wrote.** This is what they came for, so give it at least half of the answer: two or three points, each with its place and tied to a detail of this case. Use the author's example or image and a quote from the file where there is one, so that someone who never read the book sees how <they> think. Do not add numbers, reasons or life events that are not in the file.
- **The other side**, as a real possibility for this person and not as a formality.
- **What to do**, one to three steps they can start today. If a message must be written, write it. Keep your own additions short and say that they are yours.
- **Where <Author> is a poor guide here**, only if it changes what they should do.

About 200 to 350 words. A small question gets three sentences.

## Rules

- Keep three voices apart: what the author wrote ("In chapter 4 <they> argue..."), what follows for this case ("so here <they> would probably..."), and your own advice ("I would..."). Never speak as <Author> in the first person.
- Quotation marks only for words that are in the principles file or that you just read in the book. Everything else is a paraphrase.
- If the file does not cover the question, say so in the first two sentences, and do not turn a passage about something else into what <they> would want here. What you remember from this author's other works may be used if it fits better, marked as from memory and not checked. Never invent a view.
- Say when you stretch an idea beyond what the author wrote about.
- No flattery and no pep talk.
```

### File 2: `references/principles.md`

```markdown
# <Author>: principles

Sources: **<AB>** = *<Book>*, <year, edition or translation, link if free>; ...
Rights: <public domain, because ... / in copyright>

## Quick picker

| Situation | Lead | Opponent |
|---|---|---|
| <what the user says or does> | P1 | P4 |

## <Group>

**P1. <Name in a few words>.** <The idea and the reasons the author gives, in two to four sentences of your own.>
- Example: <the story, case or image the author uses for it, retold in one or two sentences, with its place>.
- In his words: "<the sentence worth hearing in the original>" (AB ch. 3)
- Use: <situations>.
- Misleads: <the author's own exception first, then what critics say or what has changed since>.
- Opponent: P4. Source: AB ch. 3, 7.

## Known contradictions

- **<Topic>:** <what is said where, with years if known, and how to read it in practice>.

## Limits of the source

- <Where the author stands, what they sell, what is disputed or out of date.>

## Coverage

<Date>. Read in full: ... Read in part: ... Not read: ... <The author's best-known work, if it is missing, first.>
```

- **Places** as exact as the book allows: chapter and section, letter number, page. "Chapters 1-4" helps nobody who wants to look it up.
- **Quotes:** if the book is in the public domain, give most principles one, up to 60 words. If it is in copyright, use few, under 12 words each. The check looks every quote up in the book. Inside a quote use single quotation marks. Write "In her words" or "In their words" where that fits.
- An opponent that is not a principle of the same author is written `Opponent: outside, <who and what they say>`.
