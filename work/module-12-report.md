# Module 12 Completion Report

## Instruction File
- Filename: instructions/use-dataextraction.agent.md

```markdown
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
```

## Script File
- Filename: tools/jira_data_extraction.py
- Language: Python

```python
"""Extract all issues of a Jira project via JQL search with paging.

Usage:
    python tools/jira_data_extraction.py --project-code EPMCIACCTL [--output data/issues.json]

Credentials and base URL come from env/.env (JIRA_BASE_URL, JIRA_PAT or
JIRA_USERNAME + JIRA_PASSWORD); field IDs come from config/config.yaml.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterator, Optional, Sequence

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from report_generator.config import (  # noqa: E402
    DEFAULT_CONFIG_PATH,
    JiraConfig,
    load_config,
    require_field_ids,
)
from report_generator.discovery import get_project_name  # noqa: E402
from report_generator.errors import MissingConfigError, ReportGeneratorError  # noqa: E402
from report_generator.jira_client import JiraClient  # noqa: E402

SEARCH_PATH = "/rest/api/2/search"
DEFAULT_PAGE_SIZE = 100
PROJECT_CODE_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
SYSTEM_FIELDS = (
    "summary",
    "description",
    "issuetype",
    "status",
    "assignee",
    "created",
    "resolutiondate",
    "labels",
    "fixVersions",
    "parent",
)
SPRINT_PAIR = re.compile(r"(\w+)=(.*?)(?=,\w+=|$)")


def validate_project_code(code: str) -> str:
    code = (code or "").strip()
    if not PROJECT_CODE_PATTERN.match(code):
        raise MissingConfigError(
            f"Invalid project code {code!r}: use letters, digits and underscores, starting with a letter"
        )
    return code.upper()


def build_jql(project_code: str) -> str:
    return f'project = "{project_code}" ORDER BY created ASC, key ASC'


def configured_custom_fields(config: JiraConfig) -> list[str]:
    ids = (
        config.story_point_field,
        config.sprint_field,
        config.epic_link_field,
        config.parent_link_field,
    )
    return [field_id for field_id in ids if field_id]


def build_field_list(config: JiraConfig) -> list[str]:
    return [*SYSTEM_FIELDS, *configured_custom_fields(config)]


def search_issues(
    client: JiraClient, jql: str, fields: Sequence[str], page_size: int = DEFAULT_PAGE_SIZE
) -> Iterator[dict[str, Any]]:
    """Yield every issue matching the JQL, following startAt/total until the last page."""
    start_at = 0
    while True:
        page = client.get(
            SEARCH_PATH,
            params={
                "jql": jql,
                "startAt": start_at,
                "maxResults": page_size,
                "fields": ",".join(fields),
            },
        )
        issues = page.get("issues") or []
        yield from issues
        # Jira may cap maxResults, so advance by what was actually returned.
        start_at += len(issues)
        if not issues or start_at >= page.get("total", 0):
            return


def parse_sprints(raw: Any) -> list[dict[str, Any]]:
    """Normalize sprint values: dicts (newer Jira) or GreenHopper toString() text (Server)."""
    sprints: list[dict[str, Any]] = []
    for item in raw or []:
        if isinstance(item, dict):
            data = item
        elif isinstance(item, str) and "[" in item:
            body = item[item.index("[") + 1 : item.rindex("]")] if "]" in item else ""
            data = {k: (None if v == "<null>" else v) for k, v in SPRINT_PAIR.findall(body)}
        else:
            continue
        sprint_id = data.get("id")
        sprints.append(
            {
                "id": int(sprint_id) if str(sprint_id).isdigit() else sprint_id,
                "name": data.get("name"),
                "state": (data.get("state") or "").lower() or None,
                "start_date": data.get("startDate"),
                "end_date": data.get("endDate"),
                "complete_date": data.get("completeDate"),
            }
        )
    return sprints


def _link_key(value: Any) -> Optional[str]:
    if isinstance(value, dict):
        return value.get("key")
    return value or None


def normalize_issue(issue: dict[str, Any], config: JiraConfig) -> dict[str, Any]:
    fields = issue.get("fields") or {}
    story_points = fields.get(config.story_point_field) if config.story_point_field else None
    assignee = fields.get("assignee") or {}
    return {
        "key": issue.get("key"),
        "summary": fields.get("summary"),
        "description": fields.get("description"),
        "issue_type": (fields.get("issuetype") or {}).get("name"),
        "status": (fields.get("status") or {}).get("name"),
        "assignee": assignee.get("displayName") or assignee.get("name"),
        "story_points": float(story_points) if isinstance(story_points, (int, float)) else None,
        "created": fields.get("created"),
        "resolution_date": fields.get("resolutiondate"),
        "sprints": parse_sprints(fields.get(config.sprint_field) if config.sprint_field else None),
        "epic": _link_key(fields.get(config.epic_link_field)) if config.epic_link_field else None,
        "parent": _link_key(fields.get("parent"))
        or (_link_key(fields.get(config.parent_link_field)) if config.parent_link_field else None),
        "labels": fields.get("labels") or [],
        "fix_versions": [v.get("name") for v in fields.get("fixVersions") or []],
    }


def startup(config_path: Path, project_code: str) -> tuple[JiraClient, JiraConfig]:
    """Validate config, HTTPS/auth settings, and that the project is reachable."""
    config = load_config(config_path)
    for warning in require_field_ids(config):
        print(f"Warning: {warning}", file=sys.stderr)
    client = JiraClient.from_env()
    print(f"Project: {project_code} - {get_project_name(client, project_code)}", file=sys.stderr)
    return client, config


def extract(client: JiraClient, config: JiraConfig, project_code: str, page_size: int) -> dict[str, Any]:
    jql = build_jql(project_code)
    issues = [
        normalize_issue(i, config)
        for i in search_issues(client, jql, build_field_list(config), page_size)
    ]
    return {"project": project_code, "jql": jql, "count": len(issues), "issues": issues}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Extract Jira issues for a project.")
    parser.add_argument("--project-code", required=True, help="Jira project key, e.g. EPMCIACCTL")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--page-size", type=int, default=DEFAULT_PAGE_SIZE, help="issues per request")
    parser.add_argument("--output", type=Path, help="write JSON to this file instead of stdout")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    try:
        if args.page_size < 1:
            raise MissingConfigError("--page-size must be at least 1")
        project_code = validate_project_code(args.project_code)
        client, config = startup(args.config, project_code)
        result = extract(client, config, project_code, args.page_size)
    except ReportGeneratorError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    text = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text)
    print(f"Extracted {result['count']} issues", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## Script Execution Output
Command: `python tools\jira_data_extraction.py --help`

```
usage: jira_data_extraction.py [-h] --project-code PROJECT_CODE
                               [--config CONFIG] [--page-size PAGE_SIZE]
                               [--output OUTPUT]

Extract Jira issues for a project.

options:
  -h, --help            show this help message and exit
  --project-code PROJECT_CODE
                        Jira project key, e.g. EPMCIACCTL
  --config CONFIG
  --page-size PAGE_SIZE
                        issues per request
  --output OUTPUT       write JSON to this file instead of stdout
```