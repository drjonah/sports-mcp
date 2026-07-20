"""Exceptions to be shared accross  APIs."""


class APIError(Exception):
    """Base error raised for API failures."""

    def __init__(
        self,
        message: str,
        *,
        endpoint: str,
        status_code: int | None = None,
    ) -> None:
        """Initialize the error."""
        super().__init__(message)
        self.endpoint = endpoint
        self.status_code = status_code


class RateLimitError(APIError):
    """Raised when API responds with HTTP 429 (rate limited)."""
