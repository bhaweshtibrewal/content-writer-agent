# Changelog

All notable changes to Content Writer are listed here. Versions follow semantic versioning.

## v0.6.2

- `number_check.py` reads the whole scale: lakhs, crores, trillion, hundred thousand, lakh crore and `3.5 M`. Before, 12 lakhs against a source with 12 crores was OK, because only the 12 was read.
- `$1,234` against a source with the same number in euros is no longer OK.
- Figures it skipped without a word are now checked: `_35%_` in italics, `Rs.1,500`, `EUR150`, `.5%` and a figure between `<` and `>` such as "<10% of orders and >50% of shops".
- A figure whose "million" or "percent" stands on the next line of the draft is read as one figure. Before, it was NOT FOUND.

## v0.6.1

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.6.0

- Fixed: `number_check.py` stopped with an error on Python 3.9, the Python that comes with a Mac.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.5.2

- The page has a new title: "Content Writer: articles worth reading, with facts you can prove". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.1

- Fixed: when the draft lay in the sources folder, for example with `--sources .`, it counted as its own source. Every invented quotation and every figure was then found and the exit code was 0. `quote_check.py` and `number_check.py` leave the draft and a copy of it out now and say so. If your draft lies beside its sources, run both checks again.
- Not seen: an older version of the draft in the sources folder still counts as a source. Keep drafts out of it.
- Fixed: a saved page with many open brackets took many seconds to read. It is quick now.
- Fixed: text from a draft or a source could carry codes that change your terminal. They are left out now.

## v0.5.0

- New: `number_check.py` looks up every number, percentage and date of a draft in the saved sources, prints the source line
  and does the sums again. "From 66 to 38, a drop of 58%" is named, with the right result. Tests included.
- New: three questions before the outline (a number of your own, something that failed, one real case). The answers are saved
  as a source, so both scripts check them.
- Changed: `quote_check.py` took 53 seconds on a draft of 700 KB with everything in one paragraph. It takes about one.
- `SKILL.md` is shorter and gives a first result before it asks anything.
- New example: `examples/shop/`, with invented figures.

## v0.4.1

Fixes to `quote_check.py`. Some of these gave a false "all good", so run it again on drafts you passed before.

- Fixed: an invented quote that wrapped over a line was not seen at all. Quotes may now wrap, and line breaks match spaces.
- Fixed: quotes in single, low-high or angle marks were not seen. They are checked now.
- Fixed: a block quote was checked line by line, so a changed short line passed. The whole block is now one quote.
- Fixed: a quote that was opened and never closed was skipped without a word. It is named and the exit code is 1.
- Fixed: part of a word counted as a match. Only whole words match now.
- Fixed: an empty draft or a sources folder with nothing to read passed. That is now exit 2. Files it cannot read, such as a PDF, are named.
- Fixed: a true quote from a page saved as HTML was reported missing because of codes such as `&rsquo;` or tags inside the sentence.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `content-writer-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
