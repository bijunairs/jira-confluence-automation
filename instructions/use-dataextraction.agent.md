- Use `tools/jira_data_extraction.py` to pull all issues of one Jira project as normalized JSON: key, summary, description, issue type, status, assignee, story points, created, resolution date, sprints, epic, parent, labels, fix versions.
  + Use for: raw issue data for reports, metrics, data-quality checks, or when asked to "extract/export/fetch Jira issues".
  + Not for: field discovery (use `python -m report_generator discover-fields`, see `./instructions/discover-jira-fields.agent.md`), changelogs, active/future sprint resolution, or writing to Jira - the tool is read-only.
- Prerequisites - check before running:
  + `JIRA_BASE_URL` (must be `https://`) and either `JIRA_PAT` or `JIRA_USERNAME` + `JIRA_PASSWORD` in env or `.env`; PAT wins when both are set.
  + `story_point_field` and `sprint_field` set in `config/config.yaml`; otherwise the tool fails with `Missing config: ...` - run `discover-fields` and ask the user to confirm IDs, never guess them.
  + Optional `epic_link_field`, `parent_link_field` in `config/config.yaml`; without them `epic` is `null` and `parent` comes from the system `parent` field only.
  + Dependencies installed: `pip install -r requirements.txt`.
  + Never print, log, or echo credentials; never ask the user to paste them into chat.
- Get the project code from the user (e.g. `EPMCIACCTL`); default to `jira.project_key` from `config/config.yaml` only after confirming.
  + Accepted: letters, digits, underscores, starting with a letter; case-insensitive, converted to upper case.
- Invoke from project root:
  + `python tools/jira_data_extraction.py --project-code <KEY> [--output <file.json>] [--page-size N] [--config <path>]`
  + Example: `python tools/jira_data_extraction.py --project-code EPMCIACCTL --output data/issues.json`
  + `--output` writes UTF-8 JSON and creates parent folders; without it JSON goes to stdout.
  + Prefer `--output data/<KEY>_issues.json` for large projects - `data/` is git-ignored; never commit extracted data.
  + `--page-size` default `100`; lower it only if Jira times out. Paging is automatic until all pages are read.
  + Progress, warnings, and errors go to stderr: `Project: <KEY> - <name>`, `Extracted N issues`.
- Output shape: `{"project", "jql", "count", "issues": [...]}`.
  + JQL used: `project = "<KEY>" ORDER BY created ASC, key ASC`.
  + Issue keys: `key`, `summary`, `description`, `issue_type`, `status`, `assignee`, `story_points`, `created`, `resolution_date`, `sprints`, `epic`, `parent`, `labels`, `fix_versions`.
  + `sprints` is a list of `{id, name, state, start_date, end_date, complete_date}`; `state` is lower case.
  + Missing values are `null` (or `[]` for lists) - unestimated issues have `story_points: null`; treat as zero only where the spec says so.
- Exit codes and errors:
  + `0` success; `1` sanitized failure printed as `Error: ...`.
  + Invalid project code, non-HTTPS URL, or missing config/credentials → fix the setting named in the message and rerun.
  + HTTP 401/403 → credentials rejected; ask the user to check them. HTTP 404 on the project → wrong code or no access.
  + Network or TLS error → report as is; never disable certificate verification.
  + No retry logic yet (Phase 2 backlog); rerun once on a transient timeout, then report.
- Report results to the user:
  + State project, issue count, and output file path; do not paste the full JSON.
  + Summarize only what was asked (e.g. counts by status or issue type) - compute from the JSON with a script, not by reading it by eye.
  + Mention warnings from stderr (e.g. fields not configured) and data gaps such as issues with `story_points: null` or no sprint.
- Reuse in code: `from tools.jira_data_extraction import extract, startup` → `startup(config_path, code)` returns `(client, config)`; `extract(client, config, code, page_size)` returns the output dict.
- Tests: `python -m pytest tests/test_jira_data_extraction.py -q` (mocked HTTP, no live Jira access) - run after changing the tool.