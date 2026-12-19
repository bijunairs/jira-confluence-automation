import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures" / "jira"
BASE = "https://jira.example.com"
SECRET_PAT = "pat-secret-value"
SECRET_PASSWORD = "pw-secret-value"


@pytest.fixture
def load():
    def _load(name):
        return json.loads((FIXTURES / name).read_text(encoding="utf-8"))

    return _load


@pytest.fixture
def pat_env(monkeypatch, tmp_path):
    """PAT credentials in the real environment; cwd has no .env file."""
    monkeypatch.chdir(tmp_path)
    for var in ("JIRA_USERNAME", "JIRA_PASSWORD"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("JIRA_BASE_URL", BASE)
    monkeypatch.setenv("JIRA_PAT", SECRET_PAT)