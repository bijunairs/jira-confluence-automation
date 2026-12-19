# Python Calculator

A simple command-line calculator with reusable functions for addition, subtraction, and multiplication.

The `multiply(a, b)` function returns the product of its two arguments. For example:

```python
from calculator import multiply

print(multiply(10, 5))  # 50
```

Run the calculator demonstration, including multiplication, with:

```bash
python src/main.py
```

## Weekly status report generator

Setup: `pip install -r requirements.txt`, copy `.env.example` to `.env` and fill in the placeholders (`JIRA_BASE_URL` must be `https://`; use `JIRA_PAT`, or `JIRA_USERNAME` and `JIRA_PASSWORD`).

Discover the Jira custom field IDs, project, and Scrum board:

```bash
python -m report_generator discover-fields
```

Paste the printed `story_point_field` and `sprint_field` lines into `config/config.yaml`. Run tests with `python -m pytest tests -q`.

### Troubleshooting

- `Missing config: story_point_field` / `sprint_field`: commands other than `discover-fields` refuse to start until both field IDs are set. Run `discover-fields` and copy the IDs. Field IDs are never guessed.
- Several candidate fields listed: none is chosen automatically; pick the right one and set it in `config/config.yaml`.
- Several Scrum boards listed: set `board_id` in `config/config.yaml`.
- Run without field IDs: set `allow_missing_fields: true` under `jira:`. `generate` then counts story points as zero, skips sprint-based metrics, and adds a data-quality warning naming each missing field.
- `Jira rejected the credentials (HTTP 401/403)`: check the token or username/password; messages never include credential values.