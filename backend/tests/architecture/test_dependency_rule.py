"""Regra de dependência da Clean Architecture (docs/arquitetura.md), checada por AST.

Substitui o import-linter (o binário Rust dele é bloqueado pelo Smart App Control
na máquina de desenvolvimento) e roda igual no CI.

- shared_kernel/ e contexts/*/domain/ não importam framework nem infraestrutura.
- contexts/*/application/ não importa o domain de outro contexto.
"""

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src" / "wb"

FORBIDDEN_IN_DOMAIN = (
    "fastapi",
    "starlette",
    "aiogram",
    "sqlalchemy",
    "asyncpg",
    "httpx",
    "pydantic_settings",
    "supabase",
    "wb.platform",
    "wb.bot",
    "wb.workers",
    "wb.main",
)


def imported_modules(path: Path) -> list[tuple[int, str]]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.extend((node.lineno, alias.name) for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.append((node.lineno, node.module))
    return found


def is_forbidden(module: str, forbidden: tuple[str, ...]) -> bool:
    return any(module == f or module.startswith(f + ".") for f in forbidden)


def pure_layer_files() -> list[Path]:
    files = list((SRC / "shared_kernel").rglob("*.py"))
    files += list(SRC.glob("contexts/*/domain/**/*.py"))
    return files


def test_source_tree_exists() -> None:
    assert (SRC / "shared_kernel").is_dir()
    assert (SRC / "contexts").is_dir()


def test_domain_and_shared_kernel_do_not_import_frameworks_or_infrastructure() -> None:
    violations = []
    for path in pure_layer_files():
        context = path.relative_to(SRC).parts
        own_infra = (
            (
                f"wb.contexts.{context[1]}.infrastructure",
                f"wb.contexts.{context[1]}.api",
            )
            if context[0] == "contexts"
            else ()
        )
        for line, module in imported_modules(path):
            if is_forbidden(module, FORBIDDEN_IN_DOMAIN + own_infra):
                violations.append(f"{path.relative_to(SRC)}:{line} importa {module}")
    assert not violations, "\n".join(violations)


def test_application_does_not_import_other_contexts_domain() -> None:
    violations = []
    for path in SRC.glob("contexts/*/application/**/*.py"):
        own = path.relative_to(SRC).parts[1]
        for line, module in imported_modules(path):
            parts = module.split(".")
            if (
                len(parts) >= 4
                and parts[:2] == ["wb", "contexts"]
                and parts[2] != own
                and parts[3] == "domain"
            ):
                violations.append(f"{path.relative_to(SRC)}:{line} importa {module}")
    assert not violations, "\n".join(violations)
