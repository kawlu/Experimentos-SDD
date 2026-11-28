"""Garante a separação de camadas (Princípio I)."""

from __future__ import annotations

import ast
from pathlib import Path

CORE_DIR = Path(__file__).resolve().parents[3] / "src" / "gitwrapper"


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def test_core_does_not_import_web_or_flask() -> None:
    offenders: list[str] = []
    for path in CORE_DIR.rglob("*.py"):
        for module in _imported_modules(path):
            root = module.split(".")[0]
            if root in {"gitwrapper_web", "flask"}:
                offenders.append(f"{path.name}: {module}")
    assert offenders == []
