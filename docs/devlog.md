# Devlog — WB Delivery

## 2026-12-02 (tarde) — Fase 1 começou: scaffold + núcleo
**Feito:**
- `just` instalado; `justfile` com dev/api/test/lint/fmt/check.
- Backend (`uv`): FastAPI com `/health`, config por env, Unit of Work async; ruff + ty + pytest.
- `shared_kernel` com TDD: Money/Quantity/UnitCost (Decimal, RN18), CPF/CNPJ (incl. alfanumérico), telefone com DDI 55 (D31), e-mail, placa, endereço, GeoPoint/Haversine, CSP, máquina de estados declarativa. **80 testes** (5 de integração).
- Frontend: Vite 8 + React 19 + Tailwind 4 com os tokens do DESIGN.md, formatadores BR e página de status chamando a API (conferida no navegador).
- CI no GitHub (gitleaks + backend com Postgres + frontend) verde; Dependabot ativo.
- PostgreSQL 17 local para testes de integração.

**Decisões:**
- Smart App Control bloqueia vários binários: ferramentas Python via `python -m`; `ty` no lugar do mypy; teste AST no lugar do import-linter; lint do front = `tsc` + Prettier (ESLint espera suporte a TS 7).
- Banco: Postgres local para testes + Supabase `wb-teste` na nuvem para rodar o app.

**Problemas:** Supabase CLI e Docker indisponíveis nesta máquina.

**Próximo passo:** criar o projeto Supabase `wb-teste` e a migration 0001 (enums, configurações, colaboradores, log_sistema, RLS, trigger append-only).

## 2026-12-02 — Kickoff do recomeço (só documentação)
**Feito:**
- Li toda a especificação original (doc v1.1, 228 p.; Mapa v1.2, 38 p.; 2 docx do bot; protótipo do hodômetro com 5 planilhas).
- 8 rodadas de perguntas ([briefing.md](briefing.md)).
- Consolidei 43 contradições em [decisoes-de-consolidacao.md](decisoes-de-consolidacao.md).
- Reescrevi a documentação para Postgres/Supabase + FastAPI + React + Render/Cloudflare, mantendo o Telegram: domínio, fluxos, arquitetura, ADRs 0001–0005, requisitos, roadmap, segurança/LGPD, custos, aprendizados, case study, pós-MVP.
- Criei o CLAUDE.md, README, PRODUCT.md, DESIGN.md, 7 agentes, 3 skills e 2 hooks.
- Movi os originais para `docs/referencias/legado/` (fora do git).

**Decisões:**
- Nível 3 (Clean + DDD, monólito modular) — [ADR 0001](adr/0001-arquitetura.md).
- Regras em Python, invariantes no banco — [ADR 0003](adr/0003-regras-em-python.md).
- Geocodificação CEP → Geoapify → pin do Telegram (Google descartado pelos termos) — [ADR 0004](adr/0004-geocodificacao.md).
- Hodômetro como Mini App — [ADR 0005](adr/0005-mini-app-hodometro.md).
- Conflito OP × RN10 resolvido como "estoque pronto + OP automática" ([D10](decisoes-de-consolidacao.md)).

**Problemas:**
- Token real do bot encontrado em texto puro no docx legado. Precisa ser revogado.
- O código da tentativa anterior (FastAPI/React) foi descartado junto com o histórico git (o repositório começa no commit de documentação). Tarefas antigas do Notion foram arquivadas.

**Próximo passo:** começar a Fase 1 (token do @wbdeliverytest_bot já revogado) → instalar `just` e fazer o scaffold do `backend/` com `uv`.
