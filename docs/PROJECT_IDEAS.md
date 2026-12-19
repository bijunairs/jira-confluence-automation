# Jira/Confluence Automation Ideas for a Manager

## 1. Weekly Sprint Health Report

**Problem it solves**
Managers spend time each week opening boards and filters to find out whether a sprint is on track. Blocked, stale and unestimated issues are easy to miss until the sprint review. A script can produce a consistent summary on a schedule.

**What it does**
- Calculates committed vs. completed story points and the sprint burn-down trend.
- Lists blocked issues, issues with no update for N days, and issues without an assignee or estimate.
- Posts the summary to a Confluence page or sends it by email.

**Data needed**
- Jira Agile API: board ID, active sprint, and sprint start/end dates.
- Issues in the sprint: key, summary, status, assignee, story points, `updated` date, flagged/blocked status, and issue links.
- Status change history (changelog) for burn-down and time-in-status.
- Confluence: target space key and page ID for publishing.
- Auth: Jira and Confluence Personal Access Tokens (see `.env`).

## 2. Team Workload and Capacity Dashboard

**Problem it solves**
Work is often unevenly distributed. Some people are overloaded while others have spare capacity, and the manager only finds out when deadlines slip. A view of open work per person makes it easier to rebalance early and plan around leave.

**What it does**
- Aggregates open issues, story points and remaining estimate per assignee across projects.
- Highlights people above or below a configurable load threshold.
- Flags overdue issues and upcoming due dates.
- Writes a per-person table to a Confluence page that refreshes on a schedule.

**Data needed**
- Jira: a JQL query for the team's projects and open statuses (for example `assignee in (...) AND resolution = Unresolved`).
- Issue fields: assignee, story points or original/remaining estimate, due date, priority, and sprint.
- A team roster (usernames) and each person's capacity per sprint. This can be a config file, or leave data from another source.
- Confluence: target space and page ID.

## 3. Meeting Notes to Jira Action Items Sync

**Problem it solves**
Action items agreed in meetings are written in Confluence pages and then lost. Nobody creates tickets, owners are unclear, and follow-up is manual. Automating this keeps decisions tied to tracked work.

**What it does**
- Scans meeting-notes pages for action items, such as Confluence task checkboxes with an assignee and due date.
- Creates a Jira issue for each new item, with a link back to the page, and records the issue key on the page so it is not duplicated.
- Reports open vs. completed action items back on the page or in a weekly digest.

**Data needed**
- Confluence: space key or a label (for example `meeting-notes`) to find pages, and page content in storage format to parse tasks.
- Parsed task fields: text, assignee, due date, and completion state.
- Jira: target project key, issue type, and a mapping from Confluence users to Jira users.
- Permission to create issues in Jira and to update pages in Confluence.
- Storage for processed task IDs, either a page property or a local file, to prevent duplicates.

---

## Common Requirements

- Base URLs and tokens for both systems, kept in `.env` and never committed.
- Jira Data Center endpoints under `/rest/api/2/` and `/rest/agile/1.0/`. Confluence endpoints under `/rest/api/`.
- A scheduler such as cron, a CI job or a Windows Task Scheduler entry, to run the automation.
- Respect for API rate limits, and read-only access where write access isn't needed.