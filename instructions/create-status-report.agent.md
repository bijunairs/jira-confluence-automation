---
description: Generate a sprint weekly status report in Markdown.
---

# Create Sprint Weekly Status Report

## Output format
- Output **Markdown** only.
- Use bullet points only; no paragraphs, tables, or prose.
- Maximum **20 lines** in total, including the title and section headings.
- Professional tone; factual and neutral.
- No fluff words (e.g., "very", "really", "just", "great", "exciting", "amazing", "basically", "hopefully").

## Required sections (in this order)
1. `## Accomplishments` – work completed this week, with Jira keys and impact.
2. `## Blockers` – impediments with owner and needed-by date; write `- None` if clear.
3. `## Next Week` – prioritised planned work.
4. `## Velocity` – story points completed vs. rolling average.
5. `## Cycle Time` – average cycle time for the week and trend vs. prior week.

## Rules
- Start with a one-line title: `# Sprint Status – Week of YYYY-MM-DD` (Monday date).
- Keep each bullet to one line; quantify wherever possible.
- Use only data from the provided sprint or Jira data; never invent figures. Write `- Data not available` when a value is missing.
- Reference Jira keys (e.g., `RBGP-MAON-123`) so items are traceable.
- Remove placeholders; the final report must contain no bracketed text.
- Verify the report is 20 lines or fewer before returning it.

## Example structure
```markdown
# Sprint Status – Week of 2026-12-01
## Accomplishments
- RBGP-MAON-101: Delivered login API; unblocks UI integration
## Blockers
- None
## Next Week
- RBGP-MAON-110: Complete report renderer
## Velocity
- 21 SP completed; rolling average 19 SP
## Cycle Time
- 3.2 days average; down 0.5 days vs. prior week
```