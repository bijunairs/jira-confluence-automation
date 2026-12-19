"""Jira HTTPS client with pluggable authentication."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from typing import Any, Mapping, Optional

import requests
from dotenv import find_dotenv, load_dotenv

from report_generator.errors import (
    InsecureUrlError,
    JiraAuthError,
    JiraHttpError,
    JiraNetworkError,
    MissingConfigError,
)

DEFAULT_TIMEOUT = (5, 30)  # (connect, read) seconds


class AuthStrategy(ABC):
    @abstractmethod
    def apply(self, session: requests.Session) -> None:
        """Attach credentials to the session."""

    def __repr__(self) -> str:
        return f"{type(self).__name__}(<redacted>)"


class BasicAuth(AuthStrategy):
    def __init__(self, username: str, password: str) -> None:
        self._username = username
        self._password = password

    def apply(self, session: requests.Session) -> None:
        session.auth = (self._username, self._password)


class PatAuth(AuthStrategy):
    def __init__(self, token: str) -> None:
        self._token = token

    def apply(self, session: requests.Session) -> None:
        session.headers["Authorization"] = f"Bearer {self._token}"


def load_env() -> None:
    """Load `.env` without overriding real environment variables."""
    load_dotenv(find_dotenv(usecwd=True), override=False)


def validate_base_url(base_url: Optional[str]) -> str:
    if not base_url:
        raise MissingConfigError("Missing configuration: JIRA_BASE_URL")
    base_url = base_url.strip()
    if not base_url.lower().startswith("https://"):
        raise InsecureUrlError("JIRA_BASE_URL must start with https://")
    return base_url.rstrip("/")


def select_auth(env: Mapping[str, str]) -> AuthStrategy:
    """Pick PAT when JIRA_PAT is set, otherwise username/password."""
    if env.get("JIRA_PAT"):
        return PatAuth(env["JIRA_PAT"])
    username, password = env.get("JIRA_USERNAME"), env.get("JIRA_PASSWORD")
    if username and password:
        return BasicAuth(username, password)
    if username:
        raise MissingConfigError("Missing configuration: JIRA_PASSWORD")
    if password:
        raise MissingConfigError("Missing configuration: JIRA_USERNAME")
    raise MissingConfigError(
        "Missing configuration: JIRA_PAT (or JIRA_USERNAME and JIRA_PASSWORD)"
    )


class JiraClient:
    def __init__(
        self,
        base_url: str,
        auth: AuthStrategy,
        timeout: tuple[float, float] = DEFAULT_TIMEOUT,
    ) -> None:
        self.base_url = validate_base_url(base_url)
        self._timeout = timeout
        self._session = requests.Session()
        self._session.verify = True
        self._session.headers["Accept"] = "application/json"
        auth.apply(self._session)

    @classmethod
    def from_env(cls, env: Optional[Mapping[str, str]] = None) -> "JiraClient":
        if env is None:
            load_env()
            env = os.environ
        base_url = validate_base_url(env.get("JIRA_BASE_URL"))
        return cls(base_url, select_auth(env))

    def get(self, path: str, params: Optional[Mapping[str, Any]] = None) -> Any:
        url = f"{self.base_url}{path}"
        try:
            response = self._session.get(
                url, params=params, timeout=self._timeout, verify=True
            )
        except requests.exceptions.SSLError:
            raise JiraNetworkError(
                f"TLS certificate verification failed for {self.base_url}"
            ) from None
        except requests.exceptions.RequestException as exc:
            raise JiraNetworkError(
                f"Network error ({type(exc).__name__}) calling {path}"
            ) from None

        if response.status_code in (401, 403):
            raise JiraAuthError(
                f"Jira rejected the credentials (HTTP {response.status_code}) for {path}"
            )
        if not response.ok:
            raise JiraHttpError(
                f"Jira request failed (HTTP {response.status_code}) for {path}"
            )
        try:
            return response.json()
        except ValueError:
            raise JiraHttpError(f"Jira returned a non-JSON response for {path}") from None