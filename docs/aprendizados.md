# Aprendizados — o que este projeto vai exercitar

Foco escolhido no kickoff: **Clean Architecture + DDD**, **bots e máquinas de estado**, **Postgres a fundo**. Em cada conceito: onde aparece no projeto e material de apoio.

## Clean Architecture + DDD

| Conceito | Onde aparece | Material |
|---|---|---|
| Regra de dependência (domínio no centro) | `contexts/*/domain` sem framework; teste AST da regra de dependência no CI | [Arquitetura hexagonal — AWS (pt-BR)](https://docs.aws.amazon.com/pt_br/prescriptive-guidance/latest/hexagonal-architectures/overview.html) · [Padrões de design em Python para Arquitetura Limpa (pt)](https://glukhov.org/pt/app-architecture/code-architecture/python-design-patterns-for-clean-architecture/) |
| Repository + Unit of Work | `platform/db`, repositórios por contexto, transação por caso de uso | *Architecture Patterns with Python* (livro grátis online, caps. 2 e 6): cosmicpython.com |
| Bounded contexts e linguagem ubíqua | [mapa-de-contextos.md](dominio/mapa-de-contextos.md), [glossario.md](dominio/glossario.md) | [Python com Hexagonal + DDD (DEV, en)](https://dev.to/hieutran25/building-maintainable-python-applications-with-hexagonal-architecture-and-domain-driven-design-chp) |
| Agregados e invariantes | `Order` (RN09/RN10), `StockLot` (PEPS), `Delivery` (CSP) — [modelo.md](dominio/modelo.md) | cosmicpython.com cap. 7 (Aggregates) |
| Value objects | `Money`, `Phone`, `Cpf`, `GeoPoint`, `DeliveryCode` | idem, cap. 1 |
| Eventos de domínio + outbox | `notificacoes_pendentes`, recálculo RN04 | [Transactional Outbox — microservices.io](https://microservices.io/patterns/data/transactional-outbox.html) |
| Exemplo de FastAPI com Clean Architecture | estrutura de `backend/` | [fastapi-clean-example (GitHub)](https://github.com/ivan-borovets/fastapi-clean-example) |

## Bots e máquinas de estado

| Conceito | Onde aparece | Material |
|---|---|---|
| Webhook, `update_id`, secret token | `/telegram/webhook` | [Telegram Bot API](https://core.telegram.org/bots/api) (setWebhook, Update) |
| FSM de conversa | `sessoes_bot` + roteamento por estado | [aiogram 3 — Finite State Machine](https://docs.aiogram.dev/en/latest/dispatcher/finite_state_machine/index.html) |
| Máquina de estados de domínio declarativa | T01–T11, P01–P08 em [maquinas-de-estado.md](dominio/maquinas-de-estado.md) | cosmicpython.com cap. 8 (Events) + o próprio `historico_estados` |
| Teclados inline e edição de mensagem | telas 1–6 do cliente | Bot API: `InlineKeyboardMarkup`, `editMessageText` |
| Mini App + validação de `initData` | hodômetro | [Telegram Mini Apps](https://core.telegram.org/bots/webapps) (LocationManager, validating data) |
| Idempotência | webhook do Telegram e do Mercado Pago | texto da outbox acima + doc do Mercado Pago (webhooks) |

## Postgres a fundo

| Conceito | Onde aparece | Material |
|---|---|---|
| Transações e isolamento | todo caso de uso ⚛ | [PostgreSQL — Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html) |
| Locks de linha (`FOR UPDATE`, `SKIP LOCKED`, ordem de lock contra deadlock) | PEPS, aceite de corrida, worker da outbox | [PostgreSQL — Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html) · [Percona: row locks](https://www.percona.com/blog/postgresql-locking-part-1-row-locks/) |
| Constraints, CHECK, índices parciais, colunas geradas | 1 Master, uma entrega ativa, `alerta_estoque` | PostgreSQL docs: Constraints, Partial Indexes, Generated Columns |
| Triggers append-only | logs, extrato, histórico | PostgreSQL docs: Trigger Functions (PL/pgSQL) |
| RLS | todas as tabelas | [Supabase — Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security) |
| pg_cron | expiração de leads, atrasados, lotes vencidos | Supabase docs: pg_cron |
| Migrations versionadas | `supabase/migrations` | Supabase docs: Local development & migrations |
| `numeric` × `float` | RN18 | PostgreSQL docs: Numeric Types |

## Como registrar
Ao fechar cada fase, acrescentar aqui o que de fato aprendeu (e o que deu errado) e linkar o PR. Isso alimenta o [case-study.md](case-study.md) e o post do LinkedIn.
