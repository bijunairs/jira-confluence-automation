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
- [`./instructions/calculate-compound-interest.agent.md`](./calculate-compound-interest.agent.md) — Run `src/compound_interest.py` to compute compound interest and present final amount and total interest.
  + Keywords: compound interest, final amount, total interest, interest calculation, principal, annual rate, compounded monthly
  + Target: `src/compound_interest.py`
  + Exceptions: lump-sum principal only; not for simple interest, loan amortization, or recurring deposits.
- [`./instructions/use-dataextraction.agent.md`](./use-dataextraction.agent.md) — Run `tools/jira_data_extraction.py` to extract all issues of a Jira project as JSON.
  + Keywords: jira data extraction, extract jira issues, export issues, fetch issues, project code, JQL search, issue export, jira_data_extraction
  + Target: `tools/jira_data_extraction.py`, `tests/test_jira_data_extraction.py`
  + Exceptions: read-only; field discovery, changelogs, and sprint resolution are separate.
- [`./instructions/creating-instructions.agent.md`](./creating-instructions.agent.md) — Create, update, and catalog instructions and skills; set up IDE wrappers and entry points.
  + Keywords: create instruction, update instruction, new instruction, create skill, instruction catalog, main.agent.md, prompt file, copilot-instructions
  + Target: `instructions/**/*.md`, `.github/prompts/*.prompt.md`