# Module 08 Completion Report

## Tracked Files
```
.gitignore
PROJECT_IDEAS.md
README.md
STATUS_REPORT_TEMPLATE.md
calculator.py
csv_to_json.py
main.py
myproject_spec.md
work/module-03-report.md
```

## Spec Commit History
Output of `git log --oneline -- project_spec.md` (empty: the spec was saved as `myproject_spec.md`, the filename requested in the task):
```
```

Output of `git log --oneline -- myproject_spec.md`:
```
fee2d74 added md file for weekly status report
```

## project_spec.md Contents
Contents of `myproject_spec.md` (the spec file in this repo):

~~~~markdown
# Weekly Status Report Generator — Technical Specification

| Item | Value |
|---|---|
| Owner | Delivery Manager (team of 8, single Jira project) |
| Status | Draft v1.0 — derived from requirements interview |
| Template | [STATUS_REPORT_TEMPLATE.md](./STATUS_REPORT_TEMPLATE.md) |

## 1. Purpose & Goals

Automate the weekly status report for **client and leadership stakeholders**. The tool pulls data from Jira, computes delivery metrics and an overall RAG status, merges in manually supplied information, and produces polished reports in three formats.

**Primary goals**
1. Cut manual report preparation to a single CLI command.
2. Emphasise **business value delivered per sprint** (the stakeholders' main interest), not just ticket counts.
3. Provide objective, repeatable metrics and an automatically computed RAG status.
4. Surface data-quality gaps (e.g. stories missing a Business Value section).

**Non-goals (v1)**: email/Teams/Slack/Confluence delivery, scheduling, Azure DevOps support, multi-project aggregation, a web UI.

## 2. Context & Constraints

| Area | Decision |
|---|---|
| Tracker | **Jira Server / Data Center** (REST API v2 + Jira Agile API) |
| Project key | `RBGP-MAON` (single project) |
| Process | Scrum, **3-week sprints** |
| Issue types | Feature, Story, Task, Bug |
| Estimation | Story points; **1 SP = 1 person-day** |
| Team size | 8 people |
| Reporting week | **Mon–Fri** |
| Run mode | Manual CLI run only |
| Delivery | Save files locally only |
| Language | No preference → **Python 3.10+** (matches existing repo) |
| Authentication | Username/password (Basic auth) via `.env` |
| History | Keep weekly snapshots for trend metrics |

## 3. Users & Audience

- **Operator:** the Delivery Manager (runs the CLI, maintains the manual input file).
- **Readers:** client and leadership. They need business outcomes, plain language, a clear RAG, and risks/asks. Per-person workload **may be shown** (confirmed).

## 4. Functional Requirements

### 4.1 Data Extraction (Jira)
- **FR-1** Authenticate to Jira Server with username/password from environment variables.
- **FR-2** Resolve the active sprint (and the next/future sprint) for the project's Scrum board via the Agile API.
- **FR-3** Fetch issues with JQL, paging through all results. Fields: key, summary, description, issuetype, status, assignee, story points, created, resolved, resolutiondate, flagged/status history (changelog), sprint, epic/parent link, labels.
- **FR-4** Fetch the changelog for cycle/lead time and scope-change detection.
- **FR-5** Handle rate limits/timeouts with retries and exponential backoff; fail with clear messages on auth or network errors.

### 4.2 Mapping Jira data to the template

| Template section | Rule (configurable) |
|---|---|
| **Accomplishments** | Issues whose status moved to a Done-category status (resolved) within the reporting week (Mon 00:00 – Fri 23:59). Grouped by Feature/Epic with business value statement. |
| **Blockers** | Issues currently in status **`Hold`** (the team's blocked marker). Show impact, owner (assignee), time on hold, and *needed-by* (manual input if supplied). |
| **Next Week's Plan** | Issues `In Progress` plus remaining items in the current sprint and, where relevant, the next sprint. Planned releases, time off and meetings come from the manual input file. |

> Assumption to confirm: "Hold" is a workflow **status**. If it is a label or the Flagged field, change `blocked.mode` in config (see §8).

### 4.3 Business Value Extraction
- **FR-6** Every story contains a **"Business Value" heading inside its Description**. Parse the text under that heading until the next heading (supports Jira wiki markup `h1.–h6.`, `*Business Value*` bold lines, and Markdown `#` headings; case-insensitive).
- **FR-7** If the section is missing or empty, the story is flagged as a **Data Quality Gap** and listed in a dedicated report section (key, summary, assignee) and counted in a metric.
- **FR-8** Business value statements are shown verbatim (trimmed) in the Accomplishments and Next Week sections, grouped per sprint/feature. No LLM is used in v1.

### 4.4 Metrics

| Metric | Definition |
|---|---|
| Sprint burndown / progress | Remaining SP per day vs. ideal line across the 3-week sprint; % complete. Built from changelog + stored snapshots. |
| Velocity | SP completed per sprint; last N sprints (default 5) and rolling average. |
| Bugs opened vs closed | Counts created vs. resolved in the reporting week and the sprint; net open bug trend. |
| Per-person workload / throughput | Per assignee: SP assigned, SP done this week, items done, items in progress, items on hold. |
| Cycle time / lead time | Cycle = first *In Progress* → Done; Lead = created → Done. Median and 85th percentile for items closed in period. |
| Scope change | SP/issues added to or removed from the sprint after sprint start (from changelog), shown as SP and % of committed. |
| Release / milestone status (RAG) | Per fix-version/milestone: % complete, due date, RAG. |
| Capacity vs. planned | Capacity = people × working days remaining (minus time off from manual input); Planned = SP in sprint (1 SP = 1 day). Show utilisation %. |
| Data quality | Count of stories missing Business Value, missing estimates, unassigned items. |

Edge cases: unestimated issues count as 0 SP and are reported as data-quality warnings; sub-tasks are excluded from SP totals unless they carry their own estimate (configurable); bugs without SP are counted but not summed.

### 4.5 Automatic RAG Status
Computed automatically; thresholds are **proposed defaults**, all configurable.

| Signal | Green | Amber | Red |
|---|---|---|---|
| Sprint progress vs. ideal burndown | ≤ 10% behind | 10–20% behind | > 20% behind |
| Blockers (`Hold`) age | none > 2 working days | any 2–3 days | any > 3 days |
| Scope change | ≤ 10% of commitment | 10–20% | > 20% |
| Capacity utilisation (planned / capacity) | ≤ 100% | 100–110% | > 110% |
| Open bug trend (net opened − closed this week) | ≤ 0 | 1–3 | > 3 |
| Release/milestone | on track | at risk (forecast slip ≤ 1 week) | forecast slip > 1 week or overdue |

**Overall RAG = worst signal**, except a single Amber-level signal alone yields Amber; two or more Reds, or any Red on progress/release, yields Red. Each report lists *why* the status was assigned.

### 4.6 Manual Input File
A version-controlled YAML file (`input/weekly_input.yaml`), edited by the Delivery Manager each week:
- Author, team name, week override (optional)
- People highlights (hiring, onboarding, recognition)
- Planned time off (person, dates) — feeds capacity calculation
- Planned meetings and releases
- Additional risks/dependencies with mitigation/ask
- Blocker annotations (issue key → needed-by date, extra context)
- Optional executive commentary / RAG override note

The tool validates the file against a schema and reports errors with line context.

### 4.7 Historical Snapshots
- **FR-9** On each run, persist a snapshot (SQLite or dated JSON in `data/snapshots/`) of sprint scope, SP remaining, issue statuses and metrics, keyed by date/sprint.
- **FR-10** Trend metrics (burndown, velocity, bug trend, scope change) combine snapshots with Jira changelog; if a snapshot is missing, fall back to changelog reconstruction.
- **FR-11** Re-running for the same week overwrites that week's snapshot (idempotent).

## 5. Output Requirements

All outputs are written to `output/<YYYY-MM-DD>/` (week start date).

| Format | File | Notes |
|---|---|---|
| Markdown | `status_report.md` | Follows [STATUS_REPORT_TEMPLATE.md](./STATUS_REPORT_TEMPLATE.md): header, Accomplishments, Blockers, Next Week's Plan, plus Metrics, RAG and Data Quality sections. |
| HTML email | `status_report.html` | Self-contained, inline CSS, email-client-safe (tables, no JS); RAG colour badges; charts embedded as base64 PNG. Ready to paste/send manually. |
| PowerPoint | `status_report.pptx` | Executive deck, ~6–8 slides: summary & RAG, business value delivered, metrics (burndown, velocity), blockers/risks, next week, data-quality gaps. |

**Report layout (all formats)**
1. Header: week of, team, author, overall RAG with reasons
2. Executive summary (business value delivered this sprint/week, in plain language)
3. Accomplishments (grouped by feature with business value)
4. Blockers & risks
5. Next week's plan (incl. releases, time off, meetings)
6. Metrics (burndown, velocity, bugs, workload, cycle/lead time, scope change, capacity)
7. Release/milestone status
8. Data-quality gaps

## 6. Non-Functional Requirements
- **Security:** Credentials only in `.env` (already git-ignored) or environment variables; never logged or written to reports. Use HTTPS and certificate verification. *Recommendation:* Jira Server/DC supports Personal Access Tokens, which are safer than a password and survive password rotation — keep the auth layer pluggable so a PAT can be swapped in. Add `output/` and `data/` to `.gitignore` as reports/snapshots contain project data.
- **Performance:** Complete a run for a single project/sprint in < 60 s.
- **Reliability:** Retries, clear errors, non-zero exit codes on failure; partial-failure messages (e.g. changelog fetch failed).
- **Maintainability:** Modular code, typed, configuration-driven, no hard-coded status names.
- **Privacy:** Per-person metrics are shown (confirmed). A `--hide-people` flag is optional future work.
- **Platform:** Windows/PowerShell primary; cross-platform Python.

## 7. Architecture

```
CLI (argparse/typer)
  └─ Orchestrator
       ├─ jira_client      – REST/Agile API, paging, retries
       ├─ models           – Issue, Sprint, Metric dataclasses
       ├─ business_value   – description parser + data-quality flags
       ├─ metrics          – burndown, velocity, bugs, workload, cycle/lead, scope, capacity
       ├─ rag              – threshold engine, reasons
       ├─ manual_input     – YAML loader + schema validation
       ├─ snapshots        – SQLite/JSON persistence
       └─ renderers        – markdown, html (Jinja2), pptx (python-pptx), charts (matplotlib)
```

**Suggested libraries:** `requests`, `python-dotenv`, `PyYAML` + `pydantic`, `Jinja2`, `python-pptx`, `matplotlib`, `pytest`.

**Suggested layout**
```
module03-task/
├─ report_generator/        # package (modules above)
├─ templates/               # report.md.j2, report.html.j2
├─ config/config.yaml
├─ input/weekly_input.yaml
├─ data/snapshots/
├─ output/
├─ tests/ (+ fixtures with sample Jira JSON)
├─ .env                     # JIRA_BASE_URL, JIRA_USERNAME, JIRA_PASSWORD
└─ myproject_spec.md
```

## 8. Configuration (`config/config.yaml`)

```yaml
jira:
  project_key: RBGP-MAON
  sprint_length_weeks: 3
  story_point_field: customfield_XXXXX   # discover at first run
  sprint_field: customfield_XXXXX
  issue_types: [Feature, Story, Task, Bug]
  done_statuses: [Done]                  # confirm actual names
  in_progress_statuses: [In Progress]    # confirm actual names
  blocked: { mode: status, value: Hold }
  sp_to_days: 1.0
reporting:
  week_start: Monday
  week_end: Friday
  team_size: 8
  velocity_sprints: 5
rag:
  progress_behind_amber: 0.10
  progress_behind_red: 0.20
  blocker_days_amber: 2
  blocker_days_red: 3
  scope_change_amber: 0.10
  scope_change_red: 0.20
  utilisation_amber: 1.00
  utilisation_red: 1.10
```

## 9. CLI Interface

```
python -m report_generator generate [--week-of YYYY-MM-DD] [--formats md,html,pptx]
                                    [--config PATH] [--input PATH] [--output-dir PATH]
                                    [--no-snapshot] [--verbose]
python -m report_generator validate-input     # check manual input file
python -m report_generator discover-fields    # list Jira custom field IDs (story points, sprint)
```
Default `--week-of` is the Monday of the current week.

## 10. Testing & Acceptance

**Testing**
- Unit tests: business-value parser (wiki/Markdown/missing), metric calculations, RAG thresholds, date/week logic, input validation.
- Integration tests using recorded Jira JSON fixtures (no live Jira needed).
- Snapshot/golden-file tests for Markdown output; manual visual check for HTML and PPTX.

**Acceptance criteria**
1. One command produces `.md`, `.html` and `.pptx` for the chosen week.
2. Accomplishments/Blockers/Next Week match Jira data per §4.2.
3. Every Done/planned story shows its Business Value; stories lacking it appear in Data Quality Gaps.
4. All nine metrics in §4.4 appear and reconcile with Jira on a sample sprint.
5. Overall RAG is computed with visible reasons and matches hand calculation on test fixtures.
6. No credentials appear in logs or outputs.
7. Re-running the same week is idempotent.

## 11. Delivery Plan

| Phase | Scope |
|---|---|
| 1 | Jira client, models, config, field discovery, fixtures |
| 2 | Mapping to template sections, business-value parser, manual input, Markdown output |
| 3 | Metrics, snapshots, RAG engine |
| 4 | HTML email and PowerPoint renderers, charts |
| 5 | Tests, hardening, README |

## 12. Open Items / Assumptions to Confirm
1. Exact workflow status names (Done, In Progress, etc.) — interview gave only `Hold`.
2. Whether `Hold` is a status (assumed) vs. label/Flagged field.
3. Jira custom field IDs for story points and sprint (resolved via `discover-fields`).
4. Interview answers given as numbers were interpreted as: auth = username/password, language = no preference (Python chosen), run = manual CLI, delivery = local files only.
5. Whether to switch to a Jira PAT instead of password (recommended).
6. Release/milestone definition (Jira fix versions assumed).
7. Future phase: email/Teams delivery, scheduling, Azure DevOps support.
~~~~