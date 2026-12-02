# WB Delivery — comandos do dia a dia. `just` lista tudo.
# Ferramentas Python rodam como `python -m ...`: no Windows do Eduardo o Smart App Control
# bloqueia os .exe lançadores (pytest.exe etc.); como módulo funciona igual no CI.

set windows-shell := ["powershell.exe", "-NoLogo", "-NoProfile", "-Command"]

default:
    @just --list

# Instala dependências do backend e do frontend
install:
    cd backend; uv sync
    cd frontend; npm ci

# Sobe API (porta 8000) e painel (porta 5173)
[windows]
dev:
    Start-Process powershell -ArgumentList '-NoExit','-Command','cd backend; uv run python -m uvicorn wb.main:app --reload --port 8000'
    cd frontend; npm run dev

# Sobe API (porta 8000) e painel (porta 5173)
[unix]
dev:
    #!/usr/bin/env bash
    trap 'kill 0' EXIT
    (cd backend && uv run python -m uvicorn wb.main:app --reload --port 8000) &
    (cd frontend && npm run dev)

# Só a API
[working-directory('backend')]
api:
    uv run python -m uvicorn wb.main:app --reload --port 8000

# Testes do backend e do frontend
test: test-back test-front

[working-directory('backend')]
test-back:
    uv run python -m pytest

[working-directory('frontend')]
test-front:
    npm test

# Lint + formatação conferida + tipos
lint: lint-back lint-front

[working-directory('backend')]
lint-back:
    uv run ruff check .
    uv run ruff format --check .
    uv run ty check src tests

[working-directory('frontend')]
lint-front:
    npm run lint

# Formata tudo
fmt:
    cd backend; uv run ruff check --fix .; uv run ruff format .
    cd frontend; npm run format

# O mesmo que o CI: lint, tipos, testes e build do frontend
check: lint test
    cd frontend; npm run build
