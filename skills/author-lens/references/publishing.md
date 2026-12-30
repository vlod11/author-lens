# Making an advisor public

Publish the ideas in your own words with links to the original sources. Public access to a post does not grant permission to redistribute it.

## Before publishing

1. Run `python scripts/lens.py check <advisor> --source <private-source-folder> --public` from the skill root. Include the posts and book text you used. If any originals are missing, report that gap. Review every file and the history separately for private material, signed URLs, raw articles, personal questions, notes and credentials. The checker cannot establish rights, confirm who wrote a post or catch every leak.
2. **No text of a book in copyright**, also not in the git history. Chapter files, notes and the book file stay outside the repository; only the marked short quotes go in. Text inside the skill (`references/book/`) is for books in the public domain. That depends on the country, and a translation has its own copyright: in the EU usually until 70 years after the translator died. Write the reason in the `Rights:` line. For a book from Project Gutenberg, link to it as the source and leave out its licence pages (`extract` does that).
3. **Say whose words these are.** Keep this line in the advisor, and in the README if the repository has one: "Based on the published ideas of X. Not written, approved or checked by them."
4. **No impersonation.** No first-person voice, photo, book cover, logo or signature. Do not name the project so that it looks official.
5. **Sources a stranger can check:** chapter and edition, direct post URL or interview timestamp. Remove principles that rest only on second-hand summaries, or mark them.
6. **Show what was read and how it tested.** Put the coverage and the test counts, with and without the advisor, where people first see it.
7. The licence covers your own text, not the author's ideas or name.

## Living authors

- Use only what they published for everyone. No private life, health or guesses about motives.
- Be stricter with the years: people change their minds, and an old view shown as current is wrong.
- Consider telling them. Many are pleased, and an objection is better before the launch.
- If they ask for a change or removal, do it.

Authors in the public domain are the easiest first example: the full text can be linked, so everyone can check every principle.

## Ways to share

| Way | Good for | Note |
|---|---|---|
| Git repository with `skills/<name>/` | People who use coding agents | Installs with `npx skills add <owner>/<repo>` |
| Zipped skill folder | Someone who uses the Claude app | They upload it where they manage skills |
| A web page with a question box | Everyone else | You pay for the answers, or visitors use their own account; needs limits and a way to report bad advice |

Start with the repository. Build the page only when people without coding agents ask for it.
