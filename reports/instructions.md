# How to Fill Out the Weekly Status Report

Copy [template.md](./template.md), save it as `status_report_YYYY-MM-DD.md` (week start date), and replace every `[bracketed placeholder]`. See [example.md](./example.md) for a completed report.

**Audience:** client and leadership. Write in plain language, lead with business outcomes, and avoid internal jargon.

## General rules
- Reporting week is Monday–Friday. Use the Monday date for **Week of**.
- Keep each bullet to one or two lines. Be specific and quantify where possible.
- Delete placeholder bullets you don't use; never leave `[brackets]` in the final report.
- Reference Jira keys (e.g. `RBGP-MAON-123`) so readers can trace items.

## Header
| Field | What to enter |
|---|---|
| Week of | Monday of the reporting week, `YYYY-MM-DD` |
| Team | Team name |
| Author | Person who prepared the report |
| Overall status | **Green** (on track), **Amber** (at risk, mitigation in place), **Red** (off track, needs intervention), followed by a one-line reason |

Rule of thumb: the overall status is the worst of the key signals (sprint progress, blocker age, scope change, capacity, bug trend, release). Always state *why*.

## Executive Summary
2–3 sentences: what business value was delivered, how healthy the project is, and any decision or help you need.

## Accomplishments
Include work that reached **Done** during the week.
- State what was delivered and its **impact**, not just the task name.
- Add a `Business value:` sub-bullet taken from the story's Business Value section.
- Include non-feature wins: resolved incidents, tech debt, and team highlights (hiring, onboarding, recognition).

## Blockers
Include items in **Hold** status and external risks or dependencies.
- Format: `[Blocker]: [impact], owner: [name], needed by: [date]`.
- For risks or dependencies, give the mitigation or the specific ask.
- Write `None` if nothing is blocked.

## Next Week's Plan
List priorities in order, each with a goal and expected outcome.
- Draw from items In Progress and the remaining sprint backlog.
- End with planned time off, meetings, and releases, since they affect capacity.

## Metrics
Fill one row per metric; add a short trend note.
- **Sprint progress:** % of sprint story points done vs. the ideal burndown.
- **Velocity:** story points completed (1 SP = 1 person-day) vs. rolling average.
- **Bugs opened / closed:** counts for the week and the net change.
- **Scope change:** SP added or removed after sprint start, as % of commitment.
- **Capacity utilisation:** planned SP ÷ (people × working days remaining, minus time off).
- **Cycle time:** working days from first *In Progress* to *Done*, for items closed this week. Report the median and 85th percentile, and the trend vs. the prior week.

## Data Quality Gaps
List stories missing a Business Value section, an estimate, or an assignee, with the issue key and assignee. Write `None this week` if clean.

## Before sending
- [ ] Week of date is a Monday
- [ ] Overall status has a reason
- [ ] Every accomplishment shows impact
- [ ] Every blocker has an owner and needed-by date
- [ ] No placeholder text remains