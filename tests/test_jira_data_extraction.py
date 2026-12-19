import json

import pytest
import responses

from report_generator.config import JiraConfig
from tests.conftest import BASE, SECRET_PAT
from tools import jira_data_extraction as jde

SEARCH_URL = f"{BASE}/rest/api/2/search"
CONFIG = JiraConfig(
    story_point_field="customfield_10004",
    sprint_field="customfield_11200",
    epic_link_field="customfield_14500",
    parent_link_field="customfield_33601",
)


def _issue(n):
    return {"key": f"ABC-{n}", "fields": {"summary": f"Issue {n}"}}


def test_project_code_is_validated_and_normalized():
    assert jde.validate_project_code(" abc_1 ") == "ABC_1"
    with pytest.raises(jde.MissingConfigError):
        jde.validate_project_code('ABC" OR project = "X')


@responses.activate
def test_search_pages_through_all_results(pat_env):
    responses.get(SEARCH_URL, json={"total": 5, "issues": [_issue(1), _issue(2)]})
    responses.get(SEARCH_URL, json={"total": 5, "issues": [_issue(3), _issue(4)]})
    responses.get(SEARCH_URL, json={"total": 5, "issues": [_issue(5)]})
    client = jde.JiraClient.from_env()

    keys = [i["key"] for i in jde.search_issues(client, "project = ABC", ["summary"], page_size=2)]

    assert keys == [f"ABC-{n}" for n in range(1, 6)]
    starts = [c.request.params["startAt"] for c in responses.calls]
    assert starts == ["0", "2", "4"]


@responses.activate
def test_search_stops_on_empty_page(pat_env):
    responses.get(SEARCH_URL, json={"total": 10, "issues": []})
    client = jde.JiraClient.from_env()
    assert list(jde.search_issues(client, "project = ABC", ["summary"])) == []


def test_normalize_issue_maps_all_fields():
    issue = {
        "key": "ABC-7",
        "fields": {
            "summary": "S",
            "description": "D",
            "issuetype": {"name": "Story"},
            "status": {"name": "Done"},
            "assignee": {"displayName": "Fake User"},
            "created": "2026-11-23T09:00:00.000+0000",
            "resolutiondate": "2026-11-30T09:00:00.000+0000",
            "labels": ["a", "b"],
            "fixVersions": [{"name": "1.0"}],
            "customfield_10004": 5,
            "customfield_14500": "ABC-1",
            "customfield_11200": [
                "com.atlassian.greenhopper.service.sprint.Sprint@1f[id=202,rapidViewId=9,"
                "state=ACTIVE,name=Sprint 2, Team A,startDate=2026-11-23,endDate=<null>]"
            ],
        },
    }
    result = jde.normalize_issue(issue, CONFIG)
    assert result["issue_type"] == "Story"
    assert result["assignee"] == "Fake User"
    assert result["story_points"] == 5.0
    assert result["epic"] == "ABC-1"
    assert result["parent"] is None
    assert result["labels"] == ["a", "b"]
    assert result["fix_versions"] == ["1.0"]
    assert result["sprints"] == [
        {
            "id": 202,
            "name": "Sprint 2, Team A",
            "state": "active",
            "start_date": "2026-11-23",
            "end_date": None,
            "complete_date": None,
        }
    ]


def test_normalize_issue_handles_missing_values_and_dict_sprints():
    issue = {
        "key": "ABC-8",
        "fields": {
            "parent": {"key": "ABC-2"},
            "customfield_11200": [{"id": 3, "name": "Sprint 3", "state": "closed"}],
        },
    }
    result = jde.normalize_issue(issue, CONFIG)
    assert result["assignee"] is None
    assert result["story_points"] is None
    assert result["parent"] == "ABC-2"
    assert result["sprints"][0]["name"] == "Sprint 3"


@responses.activate
def test_main_writes_json_and_hides_credentials(pat_env, tmp_path, capsys):
    config = tmp_path / "config.yaml"
    config.write_text(
        "jira:\n  story_point_field: customfield_10004\n  sprint_field: customfield_11200\n",
        encoding="utf-8",
    )
    out = tmp_path / "out" / "issues.json"
    responses.get(f"{BASE}/rest/api/2/project/ABC", json={"name": "Fake Project"})
    responses.get(SEARCH_URL, json={"total": 1, "issues": [_issue(1)]})

    code = jde.main(["--project-code", "abc", "--config", str(config), "--output", str(out)])

    assert code == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["count"] == 1 and data["issues"][0]["key"] == "ABC-1"
    assert 'project = "ABC"' in responses.calls[1].request.params["jql"]
    captured = capsys.readouterr()
    assert SECRET_PAT not in captured.out + captured.err


def test_main_fails_without_field_config(pat_env, tmp_path, capsys):
    config = tmp_path / "config.yaml"
    config.write_text("jira: {}\n", encoding="utf-8")
    assert jde.main(["--project-code", "ABC", "--config", str(config)]) == 1
    assert "Missing config: story_point_field" in capsys.readouterr().err