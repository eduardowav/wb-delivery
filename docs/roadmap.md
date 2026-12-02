# Roadmap — WB Delivery

Tarefas pequenas (1–2h). Toda tela segue: `/impeccable shape` → `craft` → motion com `emil-design-eng` → `/impeccable critique`/`polish`. Toda regra de negócio: teste primeiro.

## Fase 0 — Documentação (2026-12-02)
- [x] Ler e consolidar a doc v1.1 + Mapa v1.2 + hodômetro
- [x] Briefing, decisões de consolidação, domínio, fluxos, arquitetura, ADRs 0001–0005
- [x] CLAUDE.md, README, PRODUCT.md, DESIGN.md, agentes, skills e hooks do Claude
- [x] Revogar o token do @wbdeliverytest_bot no @BotFather (feito pelo Eduardo em 2026-12-02)
- [ ] Desativar o Web App antigo do Apps Script
- [x] Commit `chore: recomeço com documentação` e repositório público no GitHub

## Fase 1 — Fundação + fluxo mínimo de venda (painel)
### Scaffold
- [x] Instalar `just` e criar o `justfile` (`dev`, `api`, `test`, `lint`, `fmt`, `check`); `migrate`, `types` e `seed` entram com o banco
- [x] `backend/` com `uv`: FastAPI, pydantic-settings, SQLAlchemy Core + asyncpg, aiogram, pytest, ruff, **ty** (no lugar do mypy) e teste AST da regra de dependência (no lugar do import-linter)
- [x] `frontend/` com Vite 8 + React 19 + TS + Tailwind 4 + React Router + TanStack Query + supabase-js + motion; Vitest + Prettier
- [x] Tokens de design em `frontend/src/design/tokens.css` ligados ao Tailwind (`@theme`), claro/escuro e reduced-motion; formatadores BR (`lib/format.ts`) com testes
- [x] Banco de testes: PostgreSQL 17 local (`wb_test`, URL em `backend/.env.test`, fora do git) + serviço Postgres no CI
- [ ] Projeto Supabase **`wb-teste`** na nuvem (Auth/Realtime/Storage + migrations pelo MCP) — decidido em 2026-12-02
- [x] `GET /health` + página inicial do painel chamando o health (esqueleto que anda, conferido no navegador)
- [x] CI GitHub Actions (gitleaks + backend + frontend) + Dependabot (uv, npm, actions)
### Núcleo
- [x] `shared_kernel`: Money, Quantity, UnitCost, Phone, Email, Cpf, Cnpj (inclui o **CNPJ alfanumérico** da Receita, jul/2026), TaxId, Plate, Address, GeoPoint (Haversine), DeliveryCode (CSP) — 75 testes
- [x] `StateMachine` genérica declarativa (RN-HE04…06, coringa "qualquer não final", loop só declarado) + `minutes_between` (RN-HE08). Porta `StateHistory` entra com a migration de `historico_estados`
- [x] `platform/db`: Unit of Work async; testes de integração (commit, rollback, erro no meio) contra **PostgreSQL 17 local** e Postgres no CI
- [ ] Migration 0001: enums + `configuracoes_sistema` + `colaboradores` + `log_sistema` + RLS + trigger append-only
- [ ] Auth: validar JWT do Supabase, custom access token hook (perfil, `web_panel`), `Actor` + `Policy`
- [ ] `wb bootstrap-master` (US-01)
- [ ] Porta `Geocoder`: BrasilAPI/ViaCEP + Geoapify (verificar os termos — pendência do ADR 0004)
- [ ] Configurações (US-03): caso de uso + API + tela (shape → craft)
- [ ] Shell do painel: login, menu lateral por perfil, layout (shape → craft → audit)
### Cadastros e venda
- [ ] Colaboradores (US-04): domínio, API, tela
- [ ] Migration: clientes + log_clientes + historico_estados
- [ ] Clientes no painel (US-05) com mapa de pino
- [ ] Migration: produtos, composicao, precificacao
- [ ] Produtos + precificação (US-06) — telas
- [ ] Migration: pedidos, itens, recebimentos, log_pedidos
- [ ] Agregado `Order` (RN09, RN20, P01/P02) com testes dos exemplos 4,3 km e 8,5 km
- [ ] `confirm_order` + `finance.open_receivable` (RN12) na mesma UoW
- [ ] Novo pedido manual (US-07) — tela
- [ ] Kanban com Realtime (US-08) — tela + motion de entrada do card
- [ ] Teste ponta a ponta: colaborador → cliente → produto → pedido manual

## Fase 2 — Bot, estoque, produção, recebimento e entrega
### Bot
- [ ] Webhook + secret + dedupe de `update_id`; polling em dev; `wb set-webhook`
- [ ] Outbox `notificacoes_pendentes` + worker (envio com retry)
- [ ] `sessoes_bot` + despachante por estado + `/start` com contato nativo
- [ ] Homologação de colaborador (US-09)
- [ ] Máquina de cadastro T01–T11 (US-10) + formulário público `/cadastro` com Turnstile
- [ ] Jobs pg_cron: expirar leads (T08), sessões de pré-cadastro
- [ ] Catálogo + carrinho + pagamento no bot (US-11)
- [ ] Menu do vendedor (US-12)
### Estoque e produção
- [ ] Migration: fornecedores, horários, entradas, baixas, registro_producao, insumos_consumidos, log_estoque
- [ ] Fornecedores + horários (RN03)
- [ ] Entrada de NF (US-14: RN05 + RN13 + `financeiro_pagamentos`)
- [ ] Algoritmo PEPS com `FOR UPDATE` + **teste de concorrência**
- [ ] Baixas (US-15)
- [ ] Ficha técnica + recálculo de custo via outbox (US-16)
- [ ] OP antecipada (US-17) — tela com simulação
- [ ] Iniciar produção RN10 (US-18): trava + estoque pronto + OP automática
- [ ] KDS (P05c) — tela grande
### Pagamento e entrega
- [ ] BR Code estático + QR (US-13), com teste do CRC16
- [ ] Comprovante → Storage privado → fila de conferência no painel
- [ ] Migration: controle_entrega, log_entregas
- [ ] Despacho + CSP + tempo estimado (US-19)
- [ ] Fluxo do entregador no bot (US-20) + painel de exceções
- [ ] Cancelamento e estorno em cascata (US-21)
- [ ] Testes de integração das tabelas append-only (US-22)
- [ ] Teste ponta a ponta: cliente pelo bot → pedido → PIX → produção → CSP → entrega

## Fase 3 — Financeiro completo, frota, hodômetro, BI, PIX automático
- [ ] Extrato, recebimentos, pagamentos, despesa manual, saldo (US-23)
- [ ] Jobs: marcar atrasados, reter lotes vencidos, anonimizar cadastros
- [ ] Frota: veículos, gastos (RN15), relatório Cep (RN16) (US-24)
- [ ] Hodômetro: tabelas, API, Mini App com LocationManager + IndexedDB (US-25)
- [ ] Mapa ao vivo da frota (Leaflet)
- [ ] Relatórios RN-HE10–12, tempo por status, entregadores (US-26)
- [ ] Mercado Pago: PIX dinâmico + webhook idempotente (US-27)

## Fase 4 — Lançamento
- [ ] `/impeccable audit` final em todas as telas
- [ ] Lighthouse (performance, acessibilidade, boas práticas, SEO no `/cadastro`)
- [ ] Open Graph, favicon e ícones (painel e Mini App)
- [ ] Analytics leve (Cloudflare Web Analytics)
- [ ] Página 404 e estados de erro/vazio/carregando revisados
- [ ] Política de privacidade e termos publicados (LGPD)
- [ ] [seguranca.md](seguranca.md) revisado item a item + `get_advisors` sem alertas
- [ ] Projetos Supabase/Render/Pages de produção e variáveis de ambiente
- [ ] Domínio + HTTPS; webhook de produção apontado
- [ ] `engineering:deploy-checklist`
- [ ] Backup: Supabase Pro ou `pg_dump` agendado
- [ ] [case-study.md](case-study.md) completo + prints/GIF no README
- [ ] Rascunho de post para o LinkedIn

## Backlog
Ver [pos-mvp.md](pos-mvp.md).

## Pendências e bloqueios
- **Token do bot exposto** no docx legado: revogar antes de qualquer deploy.
- Termos da Geoapify sobre armazenamento (ADR 0004).
- **Smart App Control do Windows** bloqueia binários sem reputação: `pre-commit.exe`, launchers `.exe` do venv (`pytest.exe`, `mypy.exe`), mypy compilado, grimp (import-linter), oxlint nativo e o CLI do Supabase. Contornos aplicados: ferramentas como `python -m ...`, `ty` no lugar do mypy, teste AST no lugar do import-linter, lint do front = `tsc` + Prettier. **ESLint** fica para quando o typescript-eslint suportar TypeScript 7.
- **Banco local (resolvido 2026-12-02):** PostgreSQL 17 instalado no Windows para os testes de integração; app roda contra o projeto Supabase `wb-teste` na nuvem.
- `pre-commit install` falhou: o Controle de Aplicativos do Windows bloqueou o `pre-commit.exe`. Alternativas: `uv tool install pre-commit` (dá o mesmo bloqueio?), liberar o executável, ou depender do gitleaks no CI. O `gitleaks` (winget) funciona: o histórico git e os arquivos atuais foram escaneados sem vazamentos em 2026-12-02.
- Logo da marca WB Delivery: não existe ainda (DESIGN.md usa um wordmark provisório).
- Definir o domínio (`wbdelivery.com.br`?) e criar o bot de produção (o @wbdeliverytest_bot é o de teste).
