import pytest
import requests
import responses

from report_generator.config import JiraConfig, load_config, require_field_ids
from report_generator.discovery import (
    Board,
    find_candidates,
    list_scrum_boards,
    resolve_board,
)
from report_generator.errors import (
    BoardResolutionError,
    InsecureUrlError,
    JiraAuthError,
    JiraNetworkError,
    MissingConfigError,
)
from report_generator.jira_client import BasicAuth, JiraClient, PatAuth, select_auth
from tests.conftest import BASE, SECRET_PASSWORD, SECRET_PAT

BOARD_URL = f"{BASE}/rest/agile/1.0/board"


# --- HTTPS and auth -------------------------------------------------------


def test_rejects_non_https_url():
    with pytest.raises(InsecureUrlError):
        JiraClient("http://jira.example.com", PatAuth("x"))


def test_missing_base_url_names_variable():
    with pytest.raises(MissingConfigError, match="JIRA_BASE_URL"):
        JiraClient.from_env({"JIRA_PAT": "x"})


def test_pat_takes_precedence_over_basic():
    env = {"JIRA_PAT": "t", "JIRA_USERNAME": "u", "JIRA_PASSWORD": "p"}
    assert isinstance(select_auth(env), PatAuth)


def test_basic_auth_selected_without_pat():
    assert isinstance(select_auth({"JIRA_USERNAME": "u", "JIRA_PASSWORD": "p"}), BasicAuth)


def test_missing_credentials_name_variables_only():
    with pytest.raises(MissingConfigError, match="JIRA_PAT") as exc:
        select_auth({})
    assert "JIRA_PASSWORD" in str(exc.value)
    with pytest.raises(MissingConfigError, match="JIRA_PASSWORD"):
        select_auth({"JIRA_USERNAME": "u"})


@responses.activate
def test_pat_sent_as_bearer_and_basic_as_authorization():
    responses.get(f"{BASE}/rest/api/2/field", json=[])
    JiraClient(BASE, PatAuth(SECRET_PAT)).get("/rest/api/2/field")
    assert responses.calls[0].request.headers["Authorization"] == f"Bearer {SECRET_PAT}"

    JiraClient(BASE, BasicAuth("u", SECRET_PASSWORD)).get("/rest/api/2/field")
    assert responses.calls[1].request.headers["Authorization"].startswith("Basic ")


@responses.activate
def test_requests_use_verify_and_timeout(monkeypatch):
    seen = {}
    original = requests.Session.get

    def spy(self, url, **kwargs):
        seen.update(kwargs)
        return original(self, url, **kwargs)

    monkeypatch.setattr(requests.Session, "get", spy)
    responses.get(f"{BASE}/rest/api/2/field", json=[])
    JiraClient(BASE, PatAuth("x")).get("/rest/api/2/field")
    assert seen["verify"] is True
    assert seen["timeout"]


def test_auth_repr_hides_secret():
    assert SECRET_PAT not in repr(PatAuth(SECRET_PAT))
    assert SECRET_PASSWORD not in repr(BasicAuth("u", SECRET_PASSWORD))


# --- Candidate matching ---------------------------------------------------


def test_candidates_ignore_non_custom_and_wrong_type(load):
    story_points, sprints = find_candidates(load("fields.json"))
    ids = {c.field_id for c in story_points}
    assert ids == {"customfield_10016", "customfield_10031"}  # not text field, not Team
    assert [c.field_id for c in sprints] == ["customfield_10020"]


def test_single_candidates(load):
    story_points, sprints = find_candidates(load("fields_unambiguous.json"))
    assert [c.field_id for c in story_points] == ["customfield_10016"]
    assert [c.field_id for c in sprints] == ["customfield_10020"]


def test_sprint_matched_by_schema_custom_suffix():
    fields = [
        {"id": "customfield_1", "name": "Iteration", "custom": True,
         "schema": {"type": "array", "custom": "x:gh-sprint"}}
    ]
    assert find_candidates(fields)[1][0].field_id == "customfield_1"


# --- CLI ------------------------------------------------------------------


def _mock_discovery(load, fields="fields.json", boards=("boards_single.json",)):
    responses.get(f"{BASE}/rest/api/2/field", json=load(fields))
    responses.get(f"{BASE}/rest/api/2/project/EPMCIACCTL", json=load("project.json"))
    for name in boards:
        responses.get(BOARD_URL, json=load(name))


@responses.activate
def test_discover_fields_unambiguous_prints_snippet(pat_env, load, capsys):
    from report_generator.cli import main

    _mock_discovery(load, fields="fields_unambiguous.json")
    assert main(["--config", "missing.yaml", "discover-fields"]) == 0
    out = capsys.readouterr().out
    assert "customfield_10016  Story Points  number" in out
    assert "story_point_field: customfield_10016" in out
    assert "sprint_field: customfield_10020" in out
    assert "Fake Account Control Project" in out
    assert "Board: 101 - Fake Scrum Board" in out


@responses.activate
def test_discover_fields_ambiguous_chooses_none(pat_env, load, capsys):
    from report_generator.cli import main

    _mock_discovery(load)
    assert main(["--config", "missing.yaml", "discover-fields"]) == 0
    out = capsys.readouterr().out
    assert "customfield_10016" in out and "customfield_10031" in out
    assert "story_point_field: customfield_NNNNN  # choose one" in out
    assert "story_point_field: customfield_10016" not in out


@responses.activate
def test_discover_fields_all_lists_every_field(pat_env, load, capsys):
    from report_generator.cli import main

    responses.get(f"{BASE}/rest/api/2/field", json=load("fields.json"))
    assert main(["--config", "missing.yaml", "discover-fields", "--all"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("All fields (7)")
    assert "  summary  Summary  string  system" in lines
    assert "  customfield_10030  Team  string  custom" in lines
    assert lines.index("  summary  Summary  string  system") < lines.index(
        "  customfield_10030  Team  string  custom"
    )


@responses.activate
def test_discover_fields_lists_multiple_boards(pat_env, load, capsys):
    from report_generator.cli import main

    _mock_discovery(load, boards=("boards_page1.json", "boards_page2.json"))
    assert main(["--config", "missing.yaml", "discover-fields"]) == 0
    out = capsys.readouterr().out
    assert "set `board_id`" in out
    assert "103  Fake Scrum Board C" in out


@responses.activate
def test_discover_fields_no_board_fails(pat_env, load, capsys):
    from report_generator.cli import main

    _mock_discovery(load, boards=("boards_empty.json",))
    assert main(["--config", "missing.yaml", "discover-fields"]) == 1
    assert "No Scrum board found" in capsys.readouterr().err


@responses.activate
@pytest.mark.parametrize("status", [401, 403])
def test_auth_failure_exits_nonzero_without_secret(pat_env, capsys, status):
    from report_generator.cli import main

    responses.get(f"{BASE}/rest/api/2/field", status=status, body=f"denied {SECRET_PAT}")
    assert main(["--config", "missing.yaml", "discover-fields"]) == 1
    captured = capsys.readouterr()
    assert str(status) in captured.err
    assert SECRET_PAT not in captured.out + captured.err


@responses.activate
def test_network_error_exits_nonzero_without_secret(pat_env, capsys):
    from report_generator.cli import main

    responses.get(f"{BASE}/rest/api/2/field", body=requests.exceptions.ConnectionError(SECRET_PAT))
    assert main(["--config", "missing.yaml", "discover-fields"]) == 1
    captured = capsys.readouterr()
    assert "Network error" in captured.err
    assert SECRET_PAT not in captured.out + captured.err


def test_network_error_exception_has_no_secret():
    with responses.RequestsMock() as rsps:
        rsps.get(f"{BASE}/rest/api/2/field", body=requests.exceptions.ConnectionError(SECRET_PAT))
        with pytest.raises(JiraNetworkError) as exc:
            JiraClient(BASE, PatAuth(SECRET_PAT)).get("/rest/api/2/field")
    assert SECRET_PAT not in str(exc.value)


def test_auth_error_exception_has_no_secret():
    with responses.RequestsMock() as rsps:
        rsps.get(f"{BASE}/rest/api/2/field", status=401, body=SECRET_PASSWORD)
        with pytest.raises(JiraAuthError) as exc:
            JiraClient(BASE, BasicAuth("u", SECRET_PASSWORD)).get("/rest/api/2/field")
    assert SECRET_PASSWORD not in str(exc.value)


def test_cli_missing_credentials_names_variables(monkeypatch, tmp_path, capsys):
    from report_generator.cli import main

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("JIRA_BASE_URL", BASE)
    for var in ("JIRA_PAT", "JIRA_USERNAME", "JIRA_PASSWORD"):
        monkeypatch.delenv(var, raising=False)
    assert main(["--config", "missing.yaml", "discover-fields"]) == 1
    assert "JIRA_PAT" in capsys.readouterr().err


# --- Board paging and resolution -----------------------------------------


@responses.activate
def test_board_paging_follows_is_last(load):
    responses.get(BOARD_URL, json=load("boards_page1.json"))
    responses.get(BOARD_URL, json=load("boards_page2.json"))
    boards = list_scrum_boards(JiraClient(BASE, PatAuth("x")), "EPMCIACCTL")
    assert [b.board_id for b in boards] == [101, 102, 103]
    assert "startAt=2" in responses.calls[1].request.url


def test_resolve_board_rules():
    one = [Board(1, "A")]
    two = [Board(1, "A"), Board(2, "B")]
    assert resolve_board(one, None, "P") == one[0]
    assert resolve_board(two, None, "P") is None
    assert resolve_board(two, 2, "P") == two[1]
    with pytest.raises(BoardResolutionError):
        resolve_board([], None, "P")
    with pytest.raises(BoardResolutionError):
        resolve_board(two, 9, "P")


# --- Config fallback ------------------------------------------------------


def test_generate_fails_when_field_ids_missing(monkeypatch, tmp_path, capsys):
    from report_generator.cli import main

    monkeypatch.chdir(tmp_path)
    assert main(["--config", "missing.yaml", "generate"]) == 1
    err = capsys.readouterr().err
    assert "Missing config: story_point_field, sprint_field" in err
    assert "discover-fields" in err


def test_placeholder_field_ids_count_as_missing(tmp_path):
    path = tmp_path / "c.yaml"
    path.write_text("jira:\n  story_point_field: customfield_XXXXX\n  sprint_field: customfield_10020\n")
    config = load_config(path)
    assert config.story_point_field is None
    assert config.sprint_field == "customfield_10020"
    with pytest.raises(MissingConfigError, match="Missing config: story_point_field"):
        require_field_ids(config)


def test_allow_missing_fields_returns_warnings_naming_field():
    warnings = require_field_ids(JiraConfig(allow_missing_fields=True))
    assert any("story_point_field" in w for w in warnings)
    assert any("sprint_field" in w for w in warnings)
    assert require_field_ids(
        JiraConfig(story_point_field="customfield_1", sprint_field="customfield_2")
    ) == []