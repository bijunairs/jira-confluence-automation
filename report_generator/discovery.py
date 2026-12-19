"""Field, project, and board discovery."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from report_generator.errors import BoardResolutionError
from report_generator.jira_client import JiraClient

STORY_POINT_TERMS = ("story point", "story points", "storypoints", "estimate")
PAGE_SIZE = 50


@dataclass(frozen=True)
class FieldCandidate:
    field_id: str
    name: str
    schema_type: str
    custom: bool = False


@dataclass(frozen=True)
class Board:
    board_id: int
    name: str


def _candidate(entry: dict[str, Any]) -> FieldCandidate:
    return FieldCandidate(
        field_id=entry.get("id", ""),
        name=entry.get("name", ""),
        schema_type=(entry.get("schema") or {}).get("type", "unknown"),
        custom=entry.get("custom") is True,
    )


def find_candidates(
    fields: list[dict[str, Any]],
) -> tuple[list[FieldCandidate], list[FieldCandidate]]:
    """Return (story-point candidates, sprint candidates) among custom fields."""
    story_points: list[FieldCandidate] = []
    sprints: list[FieldCandidate] = []
    for entry in fields:
        if entry.get("custom") is not True:
            continue
        name = entry.get("name", "").lower()
        schema = entry.get("schema") or {}
        if schema.get("type") == "number" and any(t in name for t in STORY_POINT_TERMS):
            story_points.append(_candidate(entry))
        if "sprint" in name or schema.get("custom", "").endswith(":gh-sprint"):
            sprints.append(_candidate(entry))
    return story_points, sprints


def list_all_fields(client: JiraClient) -> list[FieldCandidate]:
    """Every field Jira exposes: system fields first, then custom fields, each sorted by name."""
    entries = client.get("/rest/api/2/field")
    entries = sorted(entries, key=lambda e: (e.get("custom") is True, e.get("name", "").lower()))
    return [_candidate(e) for e in entries]


def discover_fields(client: JiraClient) -> tuple[list[FieldCandidate], list[FieldCandidate]]:
    return find_candidates(client.get("/rest/api/2/field"))


def get_project_name(client: JiraClient, project_key: str) -> str:
    return client.get(f"/rest/api/2/project/{project_key}").get("name", project_key)


def list_scrum_boards(client: JiraClient, project_key: str) -> list[Board]:
    boards: list[Board] = []
    start_at = 0
    while True:
        page = client.get(
            "/rest/agile/1.0/board",
            params={
                "projectKeyOrId": project_key,
                "type": "scrum",
                "startAt": start_at,
                "maxResults": PAGE_SIZE,
            },
        )
        values = page.get("values", [])
        boards.extend(Board(int(v["id"]), v.get("name", "")) for v in values)
        if page.get("isLast", True) or not values:
            return boards
        start_at += len(values)


def resolve_board(boards: list[Board], configured_id: Optional[int], project_key: str) -> Optional[Board]:
    """Return the board to use, or None when the user must choose among several."""
    if not boards:
        raise BoardResolutionError(f"No Scrum board found for project {project_key}")
    if configured_id is not None:
        for board in boards:
            if board.board_id == configured_id:
                return board
        raise BoardResolutionError(
            f"Configured board_id {configured_id} is not a Scrum board of project {project_key}"
        )
    return boards[0] if len(boards) == 1 else None