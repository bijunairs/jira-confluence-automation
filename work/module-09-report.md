# Module 09 Completion Report

## Tracked Files
.gitignore
README.md
ToDo.md
backlog.md
docs/PROJECT_IDEAS.md
docs/myproject_spec.md
reports/STATUS_REPORT_TEMPLATE.md
src/calculator.py
src/csv_to_json.py
src/main.py
work/module-03-report.md

## Backlog Commit History
eb82f2e module 9 changes commited

## backlog.md Contents
# Weekly Status Report Generator - Implementation Backlog

Source: [docs/myproject_spec.md](docs/myproject_spec.md)

## Delivery assumptions
- Priority: Jira extraction and Markdown MVP first.
- Phasing: organize work into Setup, Core Features, Integration, Testing, and Documentation.
- Target runtime: Python 3.10+ on Windows/PowerShell and cross-platform Python.
- Jira target: Jira Server/Data Center REST API v2 and Agile API.
- Initial Jira authentication: username/password from `.env`; keep an implementation path for PAT authentication.
- Manual input: `input/weekly_input.yaml`.
- Reporting week: Monday-Friday.

## Phase 1: Setup

### Project and environment
- [ ] Create the `report_generator/` Python package with modules for `jira_client`, `models`, `business_value`, `metrics`, `rag`, `manual_input`, `snapshots`, and `renderers`.
- [ ] Create `templates/`, `config/`, `input/`, `data/snapshots/`, `output/`, and `tests/fixtures/` directories.
- [ ] Add a `requirements.txt` or `pyproject.toml` with the approved runtime dependencies.
- [ ] Configure package entry points so `python -m report_generator <command>` works from the repository root.
- [ ] Add `.env.example` with JIRA base URL, username/password or PAT placeholders, and no real credentials.
- [ ] Update `.gitignore` to exclude `.env`, `output/`, `data/`, local caches, virtual environments, and generated files.
- [ ] Add a `config/config.yaml` for project key, Jira custom fields, statuses, reporting days, velocity window, and RAG thresholds.
- [ ] Define typed dataclasses or Pydantic models for Jira issues, sprints, changelog entries, metrics, RAG signals, and manual input.
- [ ] Add a baseline pytest configuration and test package structure.

### Jira field discovery
- [ ] Implement HTTPS request setup with certificate verification enabled.
- [ ] Implement pluggable Basic-auth/PAT authentication from environment variables.
- [ ] Add a `discover-fields` command that lists candidate story-point and sprint custom fields.
- [ ] Resolve the project key and board for `RBGP-MAON`.
- [ ] Document fallback behavior when the story-point or sprint field ID is not configured.
- [ ] Add fixtures for Jira project, board, sprint, issue, and changelog responses.

## Phase 2: Core Features

### Jira client and data extraction
- [ ] Implement Jira REST API authentication and startup configuration validation.
- [ ] Implement JQL issue search with paging for all result pages.
- [ ] Fetch fields for key, summary, description, issue type, status, assignee, story points, created date, resolution date, sprint, epic/parent, labels, and fix versions.
- [ ] Implement Agile API calls to resolve the active, next, and future sprints for the configured board.
- [ ] Fetch issue changelogs for status transitions, sprint changes, scope changes, and estimate changes.
- [ ] Implement retry logic with exponential backoff for timeouts and rate-limit responses.
- [ ] Add clear, sanitized exceptions for authentication failures, HTTP errors, missing configuration, and network failures.
- [ ] Add partial-failure handling so one failed changelog or metric source can be reported instead of silently discarding data.
- [ ] Exclude sub-tasks from SP totals by default while respecting a configurable estimate rule.
- [ ] Count unestimated issues as zero SP and generate data-quality warnings.

### Business value parser
- [ ] Implement parsing of Jira wiki headings such as `h1. Business Value` through `h6. Business Value`.
- [ ] Implement parsing of bold Jira lines such as `*Business Value*`.
- [ ] Implement parsing of Markdown headings such as `# Business Value`.
- [ ] Make heading matching case-insensitive and stop extraction at the next heading.
- [ ] Trim extracted statements and preserve their original text apart from surrounding whitespace.
- [ ] Flag stories with missing or empty Business Value sections as data-quality gaps.
- [ ] Include key, summary, assignee, and missing section information in each gap record.
- [ ] Count missing Business Value stories in the data-quality metric.

### Manual input
- [ ] Create `input/weekly_input.yaml` with author, team name, week override, highlights, time off, meetings, releases, risks, blocker annotations, commentary, and RAG note fields.
- [ ] Implement YAML loading and Pydantic schema validation.
- [ ] Report validation errors with file path and line context.
- [ ] Validate date ranges, issue keys, people names, and blocker annotation fields.
- [ ] Implement the `validate-input` command.
- [ ] Merge manual data into report sections and metrics without overwriting Jira-derived facts.
- [ ] Apply blocker `needed-by` dates and extra context to matching Jira issues.

### Metric calculations
- [ ] Calculate the reporting week from Monday 00:00 through Friday 23:59.
- [ ] Calculate sprint burndown remaining SP by day from changelog and snapshot data.
- [ ] Compare remaining SP with the ideal 3-week burndown and calculate percent complete.
- [ ] Calculate completed SP and rolling velocity for the configured number of prior sprints.
- [ ] Calculate bugs created, resolved, net opened-minus-closed, and sprint bug totals.
- [ ] Calculate per-assignee assigned SP, SP completed this week, items done, items in progress, and items on hold.
- [ ] Calculate cycle time from first In Progress transition to Done.
- [ ] Calculate lead time from created date to Done.
- [ ] Report median and 85th-percentile cycle and lead time.
- [ ] Calculate sprint scope-change SP and percentage from sprint start changelog history.
- [ ] Calculate release/fix-version percent complete and due-date state.
- [ ] Calculate remaining capacity as people multiplied by working days, less approved time off.
- [ ] Calculate planned SP versus capacity utilisation.
- [ ] Calculate missing estimates, missing Business Value, and unassigned issues.
- [ ] Count bugs without SP without adding them to SP totals.

### RAG engine
- [ ] Implement configurable thresholds for progress, blocker age, scope change, utilisation, bug trend, and release risk.
- [ ] Classify each RAG signal as Green, Amber, or Red.
- [ ] Mark sprint and release as Red under the overall-RAG Red rules.
- [ ] Produce a plain-language reason for every signal and the overall RAG.
- [ ] Implement worst-signal logic for the overall RAG.
- [ ] Implement the manual RAG override note without allowing it to replace visible automated reasons.
- [ ] Add unit fixtures covering Green, Amber, Red, two-Red, progress-Red, and release-Red cases.

### Markdown MVP
- [ ] Add a Jinja2 Markdown report template matching the required sections.
- [ ] Map resolved Jira issues to Accomplishments only when status moved to a Done status during the reporting week.
- [ ] Group accomplishments by Feature/Epic and include the parsed Business Value statement.
- [ ] Map current `Hold` issues to Blockers with impact, assignee, hold age, and manual needed-by/context.
- [ ] Map In Progress work and remaining sprint items to Next Week's Plan.
- [ ] Add executive summary, metrics, release status, RAG reasons, and data-quality sections.
- [ ] Include next-sprint items only where the sprint plan is relevant.
- [ ] Render all nine required metric areas in Markdown.
- [ ] Verify no credentials or environment-variable values enter report content or logs.

## Phase 3: Integration

### CLI and orchestration
- [ ] Implement `generate --week-of YYYY-MM-DD --formats md,html,pptx --config PATH --input PATH --output-dir PATH --no-snapshot --verbose`.
- [ ] Default `--week-of` to the Monday of the current reporting week.
- [ ] Implement `validate-input` and `discover-fields` subcommands.
- [ ] Validate mutually incompatible or invalid CLI arguments before network calls.
- [ ] Build an orchestrator that runs extraction, parsing, manual merge, metrics, RAG, snapshots, and renderers in dependency order.
- [ ] Return non-zero exit codes for authentication, validation, network, and render failures.
- [ ] Print concise success summaries with generated file paths.
- [ ] Add optional partial-success output with the names of failed data sources.

### Snapshots and trend data
- [ ] Implement SQLite snapshot persistence keyed by week start and sprint ID.
- [ ] Store sprint scope, remaining SP, issue status, metrics, bugs, and scope-change data.
- [ ] Make snapshot writes idempotent for the same week and sprint.
- [ ] Implement `--no-snapshot` behavior.
- [ ] Fall back to Jira changelog reconstruction when a snapshot is missing.
- [ ] Combine snapshots and changelog data for burndown, velocity, bug trend, and scope change.
- [ ] Write snapshot records atomically to avoid corrupt partial data.

### HTML renderer
- [ ] Create a self-contained Jinja2 HTML template.
- [ ] Add email-client-safe inline CSS and table-based layout with no JavaScript.
- [ ] Render RAG badges using explicit text and accessible colours.
- [ ] Embed charts as base64 PNG images.
- [ ] Include header, executive summary, accomplishments, blockers, plan, metrics, releases, and data-quality sections.
- [ ] Verify that HTML renders without external image or stylesheet dependencies.

### PowerPoint renderer
- [ ] Create approximately 6-8 slides covering RAG summary, business value, metrics, blockers/risks, next week, and data-quality gaps.
- [ ] Add a summary-and-RAG title slide.
- [ ] Add a business-value delivery slide grouped by feature or epic.
- [ ] Add a metrics slide with burndown and velocity charts.
- [ ] Add blockers, risks, next-week, and data-quality slides.
- [ ] Use readable fonts, consistent layout, and reusable PPTX theme functions.
- [ ] Export charts as embedded images and preserve plain text and tables.

### Charts
- [ ] Implement sprint burndown chart against ideal remaining-SP line.
- [ ] Implement velocity chart for the last configured number of sprints.
- [ ] Implement bug-opened-versus-closed and net-trend chart.
- [ ] Implement release completion or milestone status chart where data is available.
- [ ] Add workload chart for assignee throughput, if it fits the output layouts.

### Configuration and portability
- [ ] Make done, In Progress, Hold, sprint length, field IDs, issue types, team size, and RAG thresholds configurable.
- [ ] Add explicit validation for invalid status lists and missing custom field IDs.
- [ ] Support Windows paths and cross-platform output/input paths.
- [ ] Keep credentials in environment variables or `.env`; never serialize them.

## Phase 4: Testing

### Unit tests
- [ ] Test Jira wiki heading variants, Markdown headings, missing headings, empty sections, and next-heading boundaries.
- [ ] Test reporting-week boundaries, sprint-length calculations, and timezone/date edge cases.
- [ ] Test burndown, velocity, bug, workload, cycle-time, lead-time, scope-change, capacity, and data-quality calculations.
- [ ] Test median and 85th-percentile calculations with odd, even, and empty datasets.
- [ ] Test all RAG threshold boundaries and overall-RAG worst-signal rules.
- [ ] Test YAML schema validation and line-context error reporting.
- [ ] Test snapshot lookup, overwrite behavior, missing-snapshot fallback, and idempotence.

### Integration tests
- [ ] Create recorded Jira JSON fixtures for projects, boards, sprints, issues, changelogs, and fix versions.
- [ ] Test JQL paging across multiple pages.
- [ ] Test retry behavior for transient failures and rate limiting.
- [ ] Test authentication, network, HTTP, and partial-failure errors.
- [ ] Test field discovery against fixture data.
- [ ] Test the CLI end to end without live Jira access.
- [ ] Add Markdown golden-file tests for representative Green, Amber, and Red reports.
- [ ] Validate HTML and PPTX generation structurally and complete a manual visual check.
- [ ] Test rerunning the same week and snapshot overwrite behavior.

### Acceptance tests
- [ ] Verify one command generates `.md`, `.html`, and `.pptx` for the selected Monday.
- [ ] Verify accomplishments include only Jira issues resolved in the reporting week.
- [ ] Verify blockers show Hold status, impact, owner, hold age, and needed-by information.
- [ ] Verify Next Week's Plan includes relevant In Progress, remaining sprint, release, time off, and meeting items.
- [ ] Verify every Done or planned story has a Business Value statement or appears in Data Quality Gaps.
- [ ] Verify all nine metric areas reconcile to the fixture sprint.
- [ ] Verify RAG output matches hand-calculated fixture results and lists reasons.
- [ ] Verify credentials never appear in logs or reports.
- [ ] Verify rerunning the same week preserves idempotent snapshot/output behavior.
- [ ] Verify a normal run completes within 60 seconds for one project/sprint fixture.

## Phase 5: Documentation

- [ ] Document setup, virtual environment creation, dependencies, and Python 3.10+ requirements.
- [ ] Document `.env` configuration and credential security.
- [ ] Document Jira project, board, custom field, status, and sprint configuration.
- [ ] Document field discovery and how to populate `config/config.yaml`.
- [ ] Document the manual input YAML schema with an example for each supported field.
- [ ] Document `generate`, `validate-input`, and `discover-fields` commands.
- [ ] Document default week selection and format options.
- [ ] Document generated paths under `output/<YYYY-MM-DD>/` and snapshot storage.
- [ ] Document RAG thresholds and overall-RAG rules.
- [ ] Document snapshot behavior and changelog fallback.
- [ ] Document known Jira/DC limitations and partial-failure behavior.
- [ ] Add troubleshooting guidance for authentication, HTTPS certificates, missing fields, and API rate limits.
- [ ] Add fixture and test-run instructions.
- [ ] Add Windows/PowerShell examples and cross-platform equivalents.
- [ ] Record that the CLI is manual-only and local delivery is the v1 scope.
- [ ] Record non-goals: email/Teams/Slack/Confluence delivery, scheduling, Azure DevOps, multi-project aggregation, and web UI.

## Suggested execution order

1. Setup: package layout, dependencies, config, field discovery, and fixtures.
2. Core MVP: Jira paging and active-sprint lookup, issue mapping, Business Value parser, manual input, and Markdown.
3. Integration: CLI orchestration, snapshots, HTML, PPTX, and chart generation.
4. Testing: unit, integration, golden-file, and acceptance validation.
5. Documentation: operator guide, configuration, troubleshooting, and test instructions.