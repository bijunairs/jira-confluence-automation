"""Sanitized exception types. Messages must never contain credentials or auth headers."""


class ReportGeneratorError(Exception):
    """Base class for expected, user-facing failures."""


class MissingConfigError(ReportGeneratorError):
    """Required configuration is absent."""


class InsecureUrlError(ReportGeneratorError):
    """JIRA_BASE_URL does not use HTTPS."""


class JiraAuthError(ReportGeneratorError):
    """Jira rejected the credentials (HTTP 401/403)."""


class JiraHttpError(ReportGeneratorError):
    """Jira returned an unexpected HTTP status."""


class JiraNetworkError(ReportGeneratorError):
    """The request failed before an HTTP response was received."""


class BoardResolutionError(ReportGeneratorError):
    """No usable Scrum board could be resolved."""