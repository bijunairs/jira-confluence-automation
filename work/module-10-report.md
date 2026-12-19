# Module 10 Completion Report

## Instruction Files
```
    Directory: C:\Users\Biju_Nair\OneDrive - EPAM\Learning\Github Copilot\workspace\work\module03-task\instructions

Mode          LastWriteTime Length Name                          
----          ------------- ------ ----                          
-a---l  12/4/2026   9:26 AM   1726 create-status-report.agent.md 
-a---l  12/4/2026   8:38 PM  16823 creating-instructions.agent.md
-a---l  12/5/2026  12:42 AM   4157 discover-jira-fields.agent.md 
-a---l  12/5/2026  12:42 AM   1680 main.agent.md
```

## main.agent.md Contents
```markdown
# Instructions Catalog

Each entry below is an instruction file with a one-line description. Optional sub-fields after `+`:
- **Keywords** — trigger words/phrases: if user's request matches, load this instruction.
- **Target** — file glob pattern: if current file or context matches, consider this instruction relevant.
- **Exceptions** — edge cases or clarifications that don't fit in the one-liner.

---

- [`./instructions/create-status-report.agent.md`](./create-status-report.agent.md) — Weekly sprint status report with fixed sections and format.
  + Keywords: status report, weekly report, sprint status, team report
  + Target: `reports/*.md`
- [`./instructions/discover-jira-fields.agent.md`](./discover-jira-fields.agent.md) — Implement Jira field discovery: HTTPS/auth setup, `discover-fields` command, board resolution, fixtures, tests.
  + Keywords: jira field discovery, discover-fields, story point field, sprint field, custom field, jira auth, PAT, board resolution, customfield
  + Target: `report_generator/jira_client.py`, `config/config.yaml`, `tests/fixtures/jira/**`
  + Exceptions: retries, paging of issue search, and changelog extraction belong to Phase 2 "Jira client and data extraction".
- [`./instructions/creating-instructions.agent.md`](./creating-instructions.agent.md) — Create, update, and catalog instructions and skills; set up IDE wrappers and entry points.
  + Keywords: create instruction, update instruction, new instruction, create skill, instruction catalog, main.agent.md, prompt file, copilot-instructions
  + Target: `instructions/**/*.md`, `.github/prompts/*.prompt.md`, `.github/copilot-instructions.md`
```

## Sample Instruction
- File: discover-jira-fields.agent.md
- Contents:
```markdown
- Scope: implement the Phase 1 "Jira field discovery" backlog items in `backlog.md`; source of truth is `docs/myproject_spec.md` (FR-1, FR-2, §security, §CLI, §config).
- Target: Jira Server/Data Center REST API v2 and Agile API; project key `RBGP-MAON`; Python 3.10+.
- Build in this order; tick each item in `backlog.md` (`- [x]`) only after it is implemented and tested.
- HTTPS setup (`report_generator/jira_client.py`):
  + Use one shared `requests.Session`; set `verify=True` explicitly; never expose a switch to disable certificate verification.
  + Read `JIRA_BASE_URL` from env/`.env`; reject non-`https://` URLs with a clear error.
  + Set a request timeout on every call; no retries logic here (belongs to the Core Features phase).
- Authentication:
  + Define an auth strategy interface with `BasicAuth` (`JIRA_USERNAME`, `JIRA_PASSWORD`) and `PatAuth` (`JIRA_PAT`, sent as `Authorization: Bearer <token>`).
  + Select strategy from env: `JIRA_PAT` present → PAT; else username/password; else raise a missing-configuration error naming the missing variable names only.
  + Load `.env` with `python-dotenv`; real environment variables take precedence.
  + Never log, print, serialize, or include in exceptions any credential or auth header value.
- `discover-fields` command (`python -m report_generator discover-fields`):
  + Call `GET /rest/api/2/field`; keep only entries where `custom` is `true`.
  + Story-point candidates: name matches case-insensitively `story point`, `story points`, `storypoints`, or `estimate`; schema type `number`.
  + Sprint candidates: name matches `sprint`, or `schema.custom` ends with `:gh-sprint`.
  + Print one line per candidate: field ID, name, schema type; group under `Story points` and `Sprint`.
  + If several candidates match, list all and mark none as chosen — the user picks.
  + Print a ready-to-paste snippet for `config/config.yaml`: `story_point_field: customfield_NNNNN` and `sprint_field: customfield_NNNNN`.
  + Exit non-zero on authentication, network, or HTTP failure with a sanitized message.
- Project and board resolution:
  + Verify the project with `GET /rest/api/2/project/RBGP-MAON`; read the key from `config/config.yaml`, defaulting to `RBGP-MAON`.
  + Find the Scrum board with `GET /rest/agile/1.0/board?projectKeyOrId=RBGP-MAON&type=scrum`, paging via `startAt`/`maxResults` until `isLast` is `true`.
  + One board → use it; several → list them (ID, name) and ask the user to set the board ID in config; none → fail with a clear message.
  + Print project name, board ID, and board name.
- Fallback when field IDs are not configured:
  + Commands other than `discover-fields` fail at startup with `Missing config: story_point_field` / `sprint_field` and a hint to run `discover-fields`.
  + Never guess a field ID silently; never fall back to a hard-coded `customfield_*` value.
  + `generate` may continue only when explicitly allowed by config; then count story points as zero, skip sprint-based metrics, and add a data-quality warning naming the missing field.
  + Document this behavior in the README troubleshooting section.
- Fixtures (`tests/fixtures/jira/`):
  + Add recorded-style JSON for: field list, project, boards (single page, multi-page, empty), sprints, one issue with story points and sprint, one issue changelog.
  + Include at least one non-matching custom field and one ambiguous duplicate name to cover edge cases.
  + Use fake keys, names, URLs, and emails only; no real data or credentials.
- Tests (`tests/`, pytest, no live Jira access):
  + Mock HTTP with `responses` or `requests-mock`.
  + Cover: HTTPS enforcement, Basic vs PAT selection, missing-config error, candidate matching, ambiguous candidates, board paging, no board found, 401/403, network error, credentials absent from output and exceptions.
  + Run `python -m pytest tests -q` before marking items done.
- Safety checks before finishing:
  + `.env` is in `.gitignore`; `.env.example` has placeholders only.
  + Search the diff for secrets: `git --no-pager diff | Select-String -Pattern 'password|token'` shows names only, no values.
```
