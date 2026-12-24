# Writing guide for the docs

The docs in this project are written so that someone who knows the subject but not the project can understand what it is in **two minutes**.
Details are not deleted; they move further down or into collapsible sections.

## Why this way?

- People don't read on screen; they **scan**. The eye sees the top lines first, then the starts of lines ([NN/g, F-pattern](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/)).
- Readers come to a document with a question. If the question and the document type don't match, the reader gets lost ([Diátaxis](https://diataxis.fr/)).
- The most important information belongs at the top. The rest is for those who want it ([inverted pyramid](https://www.plainlanguage.gov/guidelines/)).

## Rules

1. **Answer first.** The first two sentences answer "what is this?" and "why does it matter?". History, method and reasoning come after.
2. **One document, one purpose.** A document is one of these four types, never a mix:

   | Type | The reader's question | In this project |
   |---|---|---|
   | Getting started | "What is this, where do I start?" | [README](../README.md) |
   | How-to | "How do I do X?" | [runbook](runbook.md) |
   | Reference | "What is the value / format of X?" | [data sources](data-sources.md), [glossary](glossary.md) |
   | Explanation | "Why is it like this?" | [architecture](architecture.md), decisions, experiments |

3. **Headings carry information.** Instead of "Results", write "The filter cut false alarms from 37% to 30%". The first two words of a heading should be meaningful.
4. **Short sentences.** A sentence stays under ≈ 20 words. A paragraph is one idea, at most three sentences.
5. **Short, flat lists.** At most 7 items, at most one sub-level.
6. **Tables only for comparison.** If the rows are the same kind of thing, use a table; if not, a list or prose.
7. **Pick your numbers.** The text holds the 1–3 most important numbers. The rest go into a table or collapsible details.
8. **Explain terms.** An abbreviation is spelled out where it first appears, or linked to the [glossary](glossary.md).
9. **Collapse details.** Sections most readers don't need go inside `<details>`.
10. **Commands are copyable.** Each command has its own code block, with its explanation on the line above.
11. **Today, not a diary.** A document describes what the system is and why it is that way. Don't write "Status (date): …" notes, date stamps, or the current state of the server. The change history is in git. The period and size of the data used in an experiment, however, are part of the experiment and stay in the method section.

## Length budget (excluding collapsible sections)

| Document | Visible part |
|---|---|
| README | ~400 words, a one-screen summary |
| Decision (ADR) | ~200 words |
| Experiment (EXP) | ~300 words |
| How-to section | 3–6 steps per task |

## Templates

<details>
<summary>Decision (ADR) template</summary>

```markdown
# ADR-NNN: <the decision itself, short>

> **Decision:** <one sentence>
> **Status:** <accepted / rejected / superseded by ADR-XXX> · Evidence: [EXP-NNN](...)

## Why?
- <at most 3 items>

## Trade-offs
- <what we lost, what we left open; at most 3 items>

<details>
<summary>Details</summary>

<parameters, numbers, rollback steps>
</details>
```
</details>

<details>
<summary>Experiment (EXP) template</summary>

```markdown
# EXP-NNN: <title phrased as a question>

> **Answer:** <1–2 sentences, result and decision>
> Decision: [ADR-NNN](...) · Code: `...`

## What we tried
<2–4 sentences>

## Result
<one table, the most important rows>

## Limitations
- <at most 3 items>

<details>
<summary>Method and full results</summary>

<old details>
</details>
```
</details>

## Sources

- [Diátaxis](https://diataxis.fr/): the four document types
- [NN/g: F-shaped pattern](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/) and [text scanning patterns](https://www.nngroup.com/articles/text-scanning-patterns-eyetracking/)
- [Google developer documentation style guide](https://developers.google.com/style/highlights)
- [plainlanguage.gov guidelines](https://www.plainlanguage.gov/guidelines/)
- [README best practices](https://github.com/jehna/readme-best-practices)
