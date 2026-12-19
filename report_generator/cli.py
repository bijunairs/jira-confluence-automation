"""Command line interface."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional, Sequence

from report_generator.config import (
    DEFAULT_CONFIG_PATH,
    JiraConfig,
    load_config,
    require_field_ids,
)
from report_generator.discovery import (
    FieldCandidate,
    discover_fields,
    get_project_name,
    list_all_fields,
    list_scrum_boards,
    resolve_board,
)
from report_generator.errors import ReportGeneratorError
from report_generator.jira_client import JiraClient


def _print_group(title: str, candidates: list[FieldCandidate]) -> None:
    print(title)
    if not candidates:
        print("  (none found)")
    for c in candidates:
        print(f"  {c.field_id}  {c.name}  {c.schema_type}")


def _snippet_line(key: str, candidates: list[FieldCandidate]) -> str:
    if len(candidates) == 1:
        return f"  {key}: {candidates[0].field_id}"
    hint = "choose one of the candidates above" if candidates else "no candidate found"
    return f"  {key}: customfield_NNNNN  # {hint}"


def run_list_all_fields() -> int:
    fields = list_all_fields(JiraClient.from_env())
    print(f"All fields ({len(fields)}): id  name  schema type  system|custom")
    for f in fields:
        print(f"  {f.field_id}  {f.name}  {f.schema_type}  {'custom' if f.custom else 'system'}")
    return 0


def run_discover_fields(config: JiraConfig) -> int:
    client = JiraClient.from_env()
    story_points, sprints = discover_fields(client)

    _print_group("Story points", story_points)
    _print_group("Sprint", sprints)
    print("\nPaste into config/config.yaml under `jira:`")
    print(_snippet_line("story_point_field", story_points))
    print(_snippet_line("sprint_field", sprints))

    print(f"\nProject: {config.project_key} - {get_project_name(client, config.project_key)}")
    boards = list_scrum_boards(client, config.project_key)
    board = resolve_board(boards, config.board_id, config.project_key)
    if board:
        print(f"Board: {board.board_id} - {board.name}")
    else:
        print("Several Scrum boards found; set `board_id` in config/config.yaml:")
        for b in boards:
            print(f"  {b.board_id}  {b.name}")
    return 0


def run_generate(config: JiraConfig) -> int:
    for warning in require_field_ids(config):
        print(f"Warning: {warning}", file=sys.stderr)
    print("generate is not implemented yet", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="report_generator")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    sub = parser.add_subparsers(dest="command", required=True)
    discover = sub.add_parser("discover-fields", help="list Jira custom field IDs (story points, sprint)")
    discover.add_argument("--all", action="store_true", help="list every field Jira exposes")
    sub.add_parser("generate", help="generate the weekly status report")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    try:
        config = load_config(args.config)
        if args.command == "discover-fields":
            return run_list_all_fields() if args.all else run_discover_fields(config)
        return run_generate(config)
    except ReportGeneratorError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1