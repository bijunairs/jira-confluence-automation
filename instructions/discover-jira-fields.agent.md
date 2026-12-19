- Scope: implement the Phase 1 "Jira field discovery" backlog items in `backlog.md`; source of truth is `docs/myproject_spec.md` (FR-1, FR-2, §security, §CLI, §config).
- Target: Jira Server/Data Center REST API v2 and Agile API; project key `EPMCIACCTL`; Python 3.10+.
- Discovered field IDs (via `discover-fields` against `EPMCIACCTL`; use these in `config/config.yaml`, never hard-code them in code):
  + `story_point_field: customfield_10004` — "Story Points" (number). Ignore the other candidate `customfield_33604` ("Original story points").
  + `sprint_field: customfield_11200` — "Sprint" (array).
  + Scrum board: ID `117960`, name "Sprint 1" (only board of the project).
  + Other relevant fields (list all with `python -m report_generator discover-fields --all`; confirm IDs there before using them):
    - Epic: `customfield_14500` Epic Link, `customfield_14501` Epic Name, `customfield_33601` Parent Link.
    - Team: `customfield_25401` (team type), `customfield_33600` (any type).
    - Flagged: `customfield_10001` and `customfield_22805`.
    - Release: `customfield_22602` (array); system field `fixVersions` is the fix version.
    - Rank: `customfield_25700`.
    - Dates: `customfield_21912` Start Date; system fields `duedate`, `created`, `resolutiondate`.
    - System fields: `status`, `assignee`, `issuetype`, `labels`, `fixVersions`, `description`, `issuelinks`, `subtasks`.
    - Business Value: four custom fields share this name (`customfield_10703` option, `customfield_31700` string, `customfield_10005` number, `customfield_34200` number); the spec parses it from `description`, so use none until the team confirms which one is filled in.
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
  + `discover-fields --all` prints every field Jira exposes (ID, name, schema type, system/custom); output must stay UTF-8 safe because field names can contain non-ASCII characters.
  + If several candidates match, list all and mark none as chosen — the user picks.
  + Print a ready-to-paste snippet for `config/config.yaml`: `story_point_field: customfield_NNNNN` and `sprint_field: customfield_NNNNN`.
  + Exit non-zero on authentication, network, or HTTP failure with a sanitized message.
- Project and board resolution:
  + Verify the project with `GET /rest/api/2/project/EPMCIACCTL`; read the key from `config/config.yaml`, defaulting to `EPMCIACCTL`.
  + Find the Scrum board with `GET /rest/agile/1.0/board?projectKeyOrId=EPMCIACCTL&type=scrum`, paging via `startAt`/`maxResults` until `isLast` is `true`.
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