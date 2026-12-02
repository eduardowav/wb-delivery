# CLAUDE.md — WB Delivery

Sistema de gestão de delivery (salgados + revenda, Belém/PA). Clientes, vendedores e entregadores usam **bot do Telegram**; Master, Gestor e Cozinha usam o **painel web**. Recomeço de um protótipo em Sheets/Apps Script: o domínio é o mesmo, a tecnologia mudou.

## Rotina de sessão
- No começo: `/retomar-projeto`. No fim: `/retomar-projeto fim` (atualiza `docs/devlog.md`, `docs/roadmap.md` e o Notion).

## Stack
Python 3.12 · FastAPI · aiogram 3 · SQLAlchemy 2 Core + asyncpg · Postgres no Supabase (RLS, Realtime, Storage, Auth, pg_cron) · React + Vite + TS + Tailwind · Render (API + bot + worker) · Cloudflare Pages (frontend). Gerência: `uv`, `ruff`, `ty`, `pytest`, `just`. **No Windows do Eduardo, o Smart App Control bloqueia `.exe` lançadores e binários sem reputação: rode ferramentas Python como `uv run python -m pytest` (nunca `uv run pytest`).**

## Comandos (a partir da Fase 1)
`just dev` · `just api` · `just test` · `just lint` · `just fmt` · `just check` (lint + tipos + testes + build, igual ao CI). Com o banco: `just migrate` · `just types` · `just seed`. Bot local em polling com o **bot de teste**, nunca o de produção.

## Arquitetura (nível 3 — Clean + DDD, monólito modular)
Contextos em `backend/src/wb/contexts/`: access, customers, catalog, inventory, production, orders, delivery, finance, fleet, settings. Cada um com `domain/ application/ infrastructure/ api/`.
**Regra de dependência:** `api|bot → application → domain ← infrastructure`. O `domain` não importa FastAPI, aiogram, SQLAlchemy, httpx nem Supabase. Um contexto só chama outro pela `application` do outro, dentro da mesma Unit of Work quando a RN é atômica (⚛).

## Fontes da verdade (leia antes de mexer)
1. `docs/decisoes-de-consolidacao.md` — como cada contradição da doc original foi resolvida.
2. `docs/dominio/regras-de-negocio.md` — RN01–RN23, RN-HE.
3. `docs/dominio/maquinas-de-estado.md` — T01–T11, P01–P08 (+P05b/c, P07b/c).
4. `docs/dominio/dicionario-de-dados.md` — tabelas, colunas e enums (nomes de tabela em PT, como na doc original).
5. `docs/dominio/perfis-e-permissoes.md` — matriz CRUD e canais.
6. `docs/dominio/glossario.md` — termo PT ↔ nome no código EN.
7. `docs/fluxos/` — bot, painel, processos.

## Termos principais
Pedido=`Order` · Item=`OrderItem` · Lote=`StockLot` · PEPS=`fifo` · Ficha técnica=`Recipe` · OP=`ProductionOrder` · Baixa=`WriteOff` · Entrega=`Delivery` · CSP=`DeliveryCode` (`^[A-Z][0-9]{3}$`) · Recebimento=`Receivable` · Pagamento=`Payable` · Livro-caixa=`CashLedgerEntry` · Homologação=`TelegramLinking` · Sessão do bot=`BotSession`.

## Convenções
- Código, pastas e commits em inglês (Conventional Commits: `feat(orders): ...`). Docs e textos de UI/bot em PT-BR.
- Dinheiro e quantidade: **sempre `Decimal`/`numeric`**, nunca `float` (RN18). Exibição BR (RN17) só na borda.
- Timestamps sempre do servidor (RN-HE02). Nada de preço, custo ou data vindo do cliente.
- Toda RN tem teste unitário em `backend/tests/unit/`; fluxos ⚛ têm teste de integração em `tests/integration/` contra Postgres real.
- Migrations SQL em `supabase/migrations/` com RLS ligada; depois de migrar, rode os avisos de segurança (`get_advisors`).
- Logs, extrato, histórico e insumos consumidos são append-only (trigger).

## Design (frontend)
Seguir `DESIGN.md` e `PRODUCT.md`. Tokens só de `frontend/src/design/` (nada de cor solta). Motion sutil pelos princípios do Emil (`emil-design-eng`). Fluxo de tela: `/impeccable shape` → `craft` → estados vazio/carregando/erro → motion → `/impeccable audit` + `polish` antes de dar como pronta.

## Não faça
- Regra de negócio em router, handler do bot ou componente React.
- Commitar `.env`, tokens, ou qualquer coisa de `docs/referencias/legado/` (tem **token real** e GPS real).
- Editar `telegram_chat_id` por formulário; aceitar contato digitado em texto.
- `DELETE` em pedidos/recebimentos; `UPDATE` em tabelas append-only.
- Julgar arquivo pelo nome: abra e veja.
- Usar a API do Google Geocoding para guardar coordenadas (termos proíbem > 30 dias; ver ADR 0004).
- Inventar regra: se a doc não cobre, registre uma nova decisão em `decisoes-de-consolidacao.md` e pergunte.

## Agentes e skills do projeto
Agentes (`.claude/agents/`): `revisor-arquitetura`, `escritor-testes`, `modelador-dominio`, `designer-ui`, `revisor-ux`, `revisor-seguranca`, `supabase-db`.
Skills (`.claude/skills/`): `novo-caso-de-uso`, `nova-tela`, `nova-migration`.

## Ferramentas recomendadas
- Design: `impeccable`, `emil-design-eng`, `ui-ux-pro-max`, `dataviz` (relatórios).
- Processo: `superpowers:brainstorming` (features grandes), `superpowers:writing-plans`, `superpowers:test-driven-development`, `superpowers:systematic-debugging`.
- Engenharia: `engineering:architecture` (novos ADRs), `engineering:code-review`, `engineering:deploy-checklist`.
- MCP: Supabase (migrations, advisors, tipos) — conector do claude.ai já disponível.
