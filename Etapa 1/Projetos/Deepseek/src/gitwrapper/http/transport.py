"""Transporte HTTP do núcleo (httpx)."""

from __future__ import annotations

import httpx

from gitwrapper.config import Settings


def build_client(settings: Settings) -> httpx.Client:
    """Cria o ``httpx.Client`` configurado (base_url, timeout, headers)."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": settings.user_agent,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if settings.token:
        headers["Authorization"] = f"Bearer {settings.token}"
    return httpx.Client(
        base_url=settings.base_url,
        timeout=settings.timeout,
        headers=headers,
    )
