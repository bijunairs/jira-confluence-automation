# Weekly Status Report
**Week of:** 2026-11-23 | **Team:** Maon Platform Team | **Author:** Alex Morgan
**Overall status:** Amber — one blocker on hold for 3 days; sprint otherwise on track

## Executive Summary
Customers can now reset their own passwords, which is expected to reduce support tickets. The sprint is 8% behind the ideal burndown, mainly because the payment gateway sandbox access is still pending. We need the client's security team to approve access by Wednesday.

## Accomplishments
- Delivered self-service password reset (`RBGP-MAON-142`)
  - Business value: reduces support calls for account lockouts, freeing about 10 agent-hours per week.
- Released order-history export to CSV (`RBGP-MAON-151`)
  - Business value: lets finance reconcile orders without manual requests to the team.
- Fixed intermittent timeout on the login API (`RBGP-MAON-160`); error rate dropped from 2.1% to 0.2%.
- Upgraded the logging library to remove a known vulnerability (tech debt).
- Welcomed Priya Nair, who joined as QA engineer and completed onboarding.

## Blockers
- Payment gateway sandbox access (`RBGP-MAON-158`): blocks testing of checkout payments, owner: Sam Lee, needed by: 2026-11-25
- Dependency on the client's identity team for SSO test accounts: mitigation is mock accounts for now; ask the client to provide real accounts by 2026-12-02.

## Next Week's Plan
- Priority 1: Complete checkout payment integration (`RBGP-MAON-158`), expected outcome: end-to-end payment test passes once sandbox access arrives.
- Priority 2: Deliver order-status notifications (`RBGP-MAON-165`), expected outcome: customers receive email updates at each order stage.
- Priority 3: Start SSO integration spike, expected outcome: findings and estimate documented.
- Time off: Jordan Kim out 2026-11-26 to 2026-11-27. Release 1.4 planned for Friday 2026-11-27. Sprint review on Thursday.

## Metrics
| Metric | This week | Trend / note |
|---|---|---|
| Sprint progress (% complete) | 62% | 8% behind ideal burndown |
| Velocity (SP) | 21 | Rolling average is 23 |
| Bugs opened / closed | 4 / 6 | Net open bugs down by 2 |
| Scope change (% of commitment) | 5% | 3 SP added after sprint start |
| Capacity utilisation | 96% | 38 SP planned vs. 40 capacity days |
| Cycle time (days, median / 85th pct) | 3.2 / 5.5 | Median down 0.5 days vs. prior week |

## Data Quality Gaps
- `RBGP-MAON-165`: missing Business Value, assignee: Jordan Kim
- `RBGP-MAON-170`: missing estimate, assignee: Priya Nair