"""Configuração do cliente (variáveis de ambiente)."""

from __future__ import annotations

import os
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

DEFAULT_BASE_URL = "https://api.github.com"
DEFAULT_TIMEOUT = 10.0
DEFAULT_USER_AGENT = "gitwrapper/1.0"


class Settings(BaseModel):
    """Configuração lida de variáveis de ambiente."""

    model_config = ConfigDict(extra="ignore")

    token: str | None = Field(default=None, repr=False)
    timeout: float = DEFAULT_TIMEOUT
    base_url: str = DEFAULT_BASE_URL
    user_agent: str = DEFAULT_USER_AGENT

    @classmethod
    def from_env(cls, environ: dict[str, str] | None = None) -> "Settings":
        env = os.environ if environ is None else environ
        values: dict[str, Any] = {}
        token = env.get("GITHUB_TOKEN")
        if token:
            values["token"] = token
        timeout = env.get("GITWRAPPER_TIMEOUT")
        if timeout:
            values["timeout"] = float(timeout)
        base_url = env.get("GITWRAPPER_BASE_URL")
        if base_url:
            values["base_url"] = base_url
        user_agent = env.get("GITWRAPPER_USER_AGENT")
        if user_agent:
            values["user_agent"] = user_agent
        return cls(**values)
