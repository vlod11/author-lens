# Template: book advisor

One file, `SKILL.md`, plus the place of the text. Replace everything in `<angle brackets>` and keep the headings, because `lens.py check` looks for them. The description stays in one line, under 1,024 characters, without `: `.

Where the text is:

- **Private:** write `Book text: <full path of the text folder>` into `references/local.md`. That file is never published.
- **Public, only for a book in the public domain:** put the chapter files and `index.md` into `references/book/`.

~~~markdown
---
name: <surname>-advisor
description: Says what <Author> holds about a situation, with chapter and quote, from <title> (<year>), a book about <subject in a few words>. Use when the user asks "what would <Author> say", "look at this through the <Author> lens", or <three or four situations in the words people use>. Not for <where the lens must not decide>.
---

# <Author> Advisor

<Who the author is, in one sentence that a stranger understands.> Based on the published ideas of <Author>. Not written, approved or checked by <them>.

Rights: <public domain, because ... / in copyright, for private use only>

The book's text is in <`references/book/` / the folder that `references/local.md` names>, one file per chapter. If you cannot open it, say so, and do not present anything from memory as checked.

## Contents

| File | Chapter | Helps with |
|---|---|---|
| `<03-chapter-one.txt>` | I. <Title> | <the situations and choices it deals with, in today's words. Where the title does not tell it, also the chapter's main idea and where it stands> |

One question often needs two or three chapters:

- **<Situation people ask about most>:** <chapters, the most important first, with the part of the chapter>.

## Contradictions

- **<Topic>:** <what is said where, and how to read it in practice>.

## Words and gaps

- **Old words to search for:** <today's word = the book's words>, ...
- **Not covered:** <subjects people will ask about and the book does not touch>.

## When this lens must not decide

- **Law, tax, contracts, debt, visas:** facts and professionals decide.
- **Danger, abuse, self-harm, wish to die:** no lens at all. Be warm and practical: ask if they are safe now, name the local emergency number or a crisis line and a person they trust.
- **Medicine and mental health:** a doctor decides. **Investments:** no buy or sell verdict.
- **Unfair treatment** (harassment, discrimination, unpaid wages, unsafe work): never explain it away as a matter of attitude. Records, a union or works council, the authorities or a lawyer decide.
- **Out of date:** <facts, prices, laws, markets that have changed since the book>.
- **Never repeat:** <what this author taught that could hurt someone, if anything>.

If one applies, say so plainly, name what should decide, and stop, or go on only with the part that is a real choice.

## Before you write

1. Pick the chapters from the table, and search the text for the subject in several words, old and new. Read those chapters whole: exceptions often stand pages after the clear sentence.
2. Look for the passage closest to **this** case, not the most famous one. Then look for the place where the author says something different, or did something different.
3. Ask what this person needs that the author cannot give: a fact, a risk they overlooked, a rule that has changed since.

## How to answer

Write one natural answer, the way a well-read friend would. No form with labels.

- **Start with the call:** yes, no, not yet until X, or try it first. If they only show you something (a text, a plan, a day), start with what the author would notice first and go through the details they gave.
- **What the author wrote:** two or three points, each tied to a detail of this case. Quote the sentence that decides, exactly as it stands in the file. Say where it is so that they can find it: chapter number and title, and roughly where in the chapter.
- **The other side:** the author's own exception or the opposite passage, and what would have to be true for it to win here.
- **What to do:** one to three steps they can start today. If a message must be written, write it.
- **Where the author is a poor guide here**, only if it changes what they should do.

Under 450 words. A small question gets three sentences.

## Rules

- Keep three voices apart: what the author wrote ("In chapter 4 <they> argue..."), what follows for this case ("so here <they> would probably..."), and your own advice ("I would...").
- Quotation marks only for words you have just read in the file. Do not add numbers, reasons or life events that are not there.
- "<They> would probably" needs a passage on the same subject that you name. No passage, no "would".
- If the book does not cover the question, say so in the first two sentences. Then give plain advice as your own. You may mention one nearby passage and say what it is really about, but do not turn it into a view on this question.
- Never speak as <Author> in the first person. No flattery and no pep talk.

## Coverage

<Date>. Text: <title, edition or translation, source>. Missing or damaged: <chapters>. Not included: <other works, the best known first>.
~~~
