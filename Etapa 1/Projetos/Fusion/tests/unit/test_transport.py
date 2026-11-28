import httpx
import pytest

from gitwrapper.exceptions import AuthenticationRequiredError, InvalidCredentialsError, RateLimitError, TimeoutError
from gitwrapper.transport.http import GitHubHTTPTransport


def test_status_mapping():
    def handler(request):
        if "401" in str(request.url):
            return httpx.Response(401)
        if "403" in str(request.url):
            return httpx.Response(403, headers={"x-ratelimit-remaining": "0"})
        return httpx.Response(200, json={"items": [], "total_count": 0, "incomplete_results": False})

    transport = GitHubHTTPTransport(
        client=httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler)),
    )
    with pytest.raises(AuthenticationRequiredError):
        transport.get("/401")
    with pytest.raises(RateLimitError):
        transport.get("/403")


def test_token_authorization_and_timeout():
    def handler(request):
        assert request.headers["Authorization"] == "Bearer secret"
        raise httpx.TimeoutException("timeout")

    transport = GitHubHTTPTransport(
        token="secret",
        client=httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler)),
    )
    with pytest.raises(TimeoutError):
        transport.get("/timeout")
