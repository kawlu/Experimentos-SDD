import os
from typing import Any, Mapping

import httpx

from gitwrapper.exceptions import (
    AuthenticationRequiredError,
    CommunicationError,
    InvalidCredentialsError,
    InvalidSearchSyntaxError,
    PermissionDeniedError,
    RateLimitError,
    ServiceUnavailableError,
    TimeoutError,
)


class GitHubHTTPTransport:
    def __init__(
        self,
        token: str | None = None,
        timeout: float = 10.0,
        client: httpx.Client | None = None,
    ) -> None:
        self.token = token if token is not None else os.getenv("GITHUB_TOKEN")
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        self.client = client or httpx.Client(
            base_url="https://api.github.com",
            headers=headers,
            timeout=httpx.Timeout(timeout),
        )
        if client is not None:
            self.client.headers.update(headers)

    def get(self, path: str, params: Mapping[str, Any] | None = None) -> dict:
        try:
            response = self.client.get(path, params=params)
        except httpx.TimeoutException as exc:
            raise TimeoutError("The GitHub service timed out") from exc
        except httpx.HTTPError as exc:
            raise CommunicationError("Unable to communicate with the GitHub service") from exc

        if response.status_code >= 200 and response.status_code < 300:
            try:
                payload = response.json()
            except (ValueError, TypeError) as exc:
                from gitwrapper.exceptions import InvalidResponseError
                raise InvalidResponseError("The GitHub service returned an incompatible response") from exc
            if not isinstance(payload, dict):
                from gitwrapper.exceptions import InvalidResponseError
                raise InvalidResponseError("The GitHub service returned an incompatible response")
            return payload

        status = response.status_code
        if status == 401:
            if self.token:
                raise InvalidCredentialsError("GitHub rejected the configured credentials")
            raise AuthenticationRequiredError("Authentication is required")
        if status == 403:
            remaining = response.headers.get("x-ratelimit-remaining")
            if remaining == "0":
                raise RateLimitError("GitHub request limit reached")
            try:
                message = str(response.json().get("message", "")).lower()
            except Exception:
                message = ""
            if "rate limit" in message or "secondary rate" in message:
                raise RateLimitError("GitHub request limit reached")
            raise PermissionDeniedError("GitHub denied this operation")
        if status == 429:
            raise RateLimitError("GitHub request limit reached")
        if status == 422:
            try:
                message = str(response.json().get("message", "")).lower()
            except Exception:
                message = ""
            if "syntax" in message or "qualifier" in message:
                raise InvalidSearchSyntaxError("The search syntax is invalid")
            raise InvalidSearchSyntaxError("The search request is invalid")
        if status == 503 or status >= 500:
            raise ServiceUnavailableError("The GitHub service is unavailable")
        if status == 404:
            raise CommunicationError("The requested GitHub resource is unavailable")
        raise CommunicationError("GitHub communication failed")
