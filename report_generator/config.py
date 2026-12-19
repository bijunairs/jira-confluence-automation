"""Configuration loading and startup validation."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

import yaml

from report_generator.errors import MissingConfigError

DEFAULT_PROJECT_KEY = "EPMCIACCTL"
DEFAULT_CONFIG_PATH = Path("config") / "config.yaml"
FIELD_ID_PATTERN = re.compile(r"^customfield_\d+$")
FIELD_SETTINGS = ("story_point_field", "sprint_field")


@dataclass(frozen=True)
class JiraConfig:
    project_key: str = DEFAULT_PROJECT_KEY
    story_point_field: Optional[str] = None
    sprint_field: Optional[str] = None
    epic_link_field: Optional[str] = None
    parent_link_field: Optional[str] = None
    board_id: Optional[int] = None
    allow_missing_fields: bool = False


def _field_id(value: Any) -> Optional[str]:
    """Return the ID only when it is a real custom field ID, not a placeholder."""
    text = str(value).strip() if value else ""
    return text if FIELD_ID_PATTERN.match(text) else None


def load_config(path: Path = DEFAULT_CONFIG_PATH) -> JiraConfig:
    if not path.exists():
        return JiraConfig()
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (yaml.YAMLError, OSError) as exc:
        raise MissingConfigError(f"Cannot read config file {path}: {type(exc).__name__}") from None
    jira = data.get("jira") or {}
    board_id = jira.get("board_id")
    return JiraConfig(
        project_key=str(jira.get("project_key") or DEFAULT_PROJECT_KEY),
        story_point_field=_field_id(jira.get("story_point_field")),
        sprint_field=_field_id(jira.get("sprint_field")),
        epic_link_field=_field_id(jira.get("epic_link_field")),
        parent_link_field=_field_id(jira.get("parent_link_field")),
        board_id=int(board_id) if board_id else None,
        allow_missing_fields=bool(jira.get("allow_missing_fields", False)),
    )


def require_field_ids(config: JiraConfig) -> list[str]:
    """Fail when field IDs are unset; return data-quality warnings if explicitly allowed."""
    missing = [name for name in FIELD_SETTINGS if getattr(config, name) is None]
    if not missing:
        return []
    if not config.allow_missing_fields:
        raise MissingConfigError(
            f"Missing config: {', '.join(missing)}. "
            "Run `python -m report_generator discover-fields` and set the IDs in config/config.yaml."
        )
    warnings = []
    if "story_point_field" in missing:
        warnings.append("story_point_field is not configured; story points counted as zero")
    if "sprint_field" in missing:
        warnings.append("sprint_field is not configured; sprint-based metrics skipped")
    return warnings