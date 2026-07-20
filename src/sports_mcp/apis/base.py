"""Shared client for API requests."""

import logging
import time
from types import TracebackType
from typing import Any, Self

import httpx

from sports_mcp.apis._exceptions import APIError, RateLimitError

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 10.0


class BaseClient:
    """Base client to share between API modules."""

    def __init__(self, base_url: str, timeout: float = DEFAULT_TIMEOUT) -> None:
        """Initialize the client."""
        self._client = httpx.AsyncClient(base_url=base_url, timeout=timeout)

    async def request(
        self, endpoint: str, params: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Issue a GET request against a v1 endpoint.

        Args:
            endpoint: The request endpoint.
            params: Query-string parameters for the request.

        Returns:
            The parsed JSON response body.

        Raises:
            APIError: For a request failure, non-2xx response, or invalid JSON.
            RateLimitError: When the API responds with HTTP 429 (rate limited).
        """
        logger.debug("request %s params=%s", endpoint, params)
        t0 = time.monotonic()
        try:
            response = await self._client.get(f"/{endpoint.lstrip('/')}", params=params)
        except httpx.HTTPError as exc:
            logger.error("request %s failed: %s", endpoint, exc)
            raise APIError(
                f"Request to {endpoint!r} failed: {exc}", endpoint=endpoint
            ) from exc

        elapsed_ms = (time.monotonic() - t0) * 1000

        if response.status_code == httpx.codes.TOO_MANY_REQUESTS:
            logger.warning("rate limited on %s (%.0fms)", endpoint, elapsed_ms)
            raise RateLimitError(
                f"Rate limited while requesting {endpoint!r}. ",
                endpoint=endpoint,
                status_code=response.status_code,
            )

        if response.is_error:
            logger.error(
                "request %s returned HTTP %d (%.0fms)",
                endpoint,
                response.status_code,
                elapsed_ms,
            )
            raise APIError(
                f"Request to {endpoint!r} returned HTTP {response.status_code}",
                endpoint=endpoint,
                status_code=response.status_code,
            )

        try:
            data = response.json()
        except ValueError as exc:
            logger.error("response from %s not valid JSON", endpoint)
            raise APIError(
                f"Response from {endpoint!r} was not valid JSON: {exc}",
                endpoint=endpoint,
                status_code=response.status_code,
            ) from exc

        logger.debug(
            "request %s returned %d (%.0fms)",
            endpoint,
            response.status_code,
            elapsed_ms,
        )
        return data

    async def aclose(self) -> None:
        """Close the underlying HTTP client and release its connections."""
        await self._client.aclose()

    async def __aenter__(self) -> Self:
        """Enter the async context manager, returning this client."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Exit the async context manager, closing the HTTP client."""
        await self.aclose()
