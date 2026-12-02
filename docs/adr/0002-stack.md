# ADR 0002 — Stack: Postgres (Supabase) + FastAPI + React, deploy Render/Cloudflare; Telegram mantido

- **Status:** aceito
- **Data:** 2026-12-02

## Contexto
O sistema original usava Google Sheets como banco e Apps Script como backend e hospedagem (Web App `doGet/doPost`, HTML Service). Isso trazia vários limites: sem transação real (RN10, RN11.1 e RN13 eram "simuladas"), sem constraint UNIQUE nem FK, concorrência frágil no PEPS, cotas e latência do Apps Script, auditoria fraca e o token do bot dentro da planilha/código. O pedido do recomeço: **banco de dados no lugar de planilhas, deploy no lugar de Apps Script, manter o Telegram.**

## Decisão

| Camada | Escolha | Por quê |
|---|---|---|
| Banco | **PostgreSQL no Supabase** | transações, constraints, triggers, RLS, `pg_cron`; Auth, Realtime e Storage no mesmo lugar; plano grátis para começar |
| Acesso a dados | **SQLAlchemy 2 Core + asyncpg**, conexão direta (pooler do Supabase) | transação de verdade e `FOR UPDATE`; o cliente REST do Supabase (usado na tentativa anterior) não faz transação entre tabelas |
| Migrations | **Supabase CLI** (`supabase/migrations/*.sql`) | SQL explícito, RLS e triggers versionados; tipos TS gerados para o frontend |
| Backend | **Python 3.12 + FastAPI + Pydantic v2** | stack padrão do Eduardo e foco de carreira |
| Bot | **aiogram 3** no mesmo processo da API, por **webhook** | assíncrono, maduro; um deploy só |
| Frontend | **React + Vite + TypeScript + Tailwind**, TanStack Query, React Router, `motion` | stack padrão; SPA estática barata de hospedar |
| Auth do painel | **Supabase Auth** (e-mail+senha) + "Entrar com Telegram" (Login Widget validado na API) | resposta da Rodada 5 |
| Tempo real | **Supabase Realtime** | substitui o polling `setInterval` da doc |
| Arquivos | **Supabase Storage** (bucket privado) | comprovantes RN23, QR PIX |
| Deploy | **Render** (API + bot + worker) · **Cloudflare Pages** (frontend) | padrão do Eduardo; Render Starter evita o "sono" de 15 min do plano grátis, que atrasaria o webhook |
| Qualidade | `uv`, `ruff`, `ty` (tipos), `pytest`, teste AST da regra de dependência, Vitest, Prettier, GitHub Actions, gitleaks, Dependabot | rigor "testes nas regras + CI". `ty` e o teste AST substituíram mypy e import-linter porque o Smart App Control da máquina de dev bloqueia os binários deles (2026-12-02) |
| Telegram | **mantido**: Bot API, botões inline, contato nativo, Mini App | requisito |

## Alternativas
- Postgres puro no Render + SQLAlchemy/Alembic: mais controle, mas exigiria implementar Auth, Realtime e Storage.
- Next.js full-stack TS: uma linguagem só, mas sai do Python.

## Consequências
- ➕ Regras atômicas de verdade; UNIQUE/FK/CHECK no banco; RLS como segunda barreira.
- ➖ Dependência do Supabase (mitigada: o domínio não conhece Supabase; Postgres é portável).
- ➖ Plano grátis do Supabase pausa projeto inativo e não tem backup: produção real deve ir para o Pro ([custos.md](../custos.md)).
