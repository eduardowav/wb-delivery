# Arquitetura

**Nível 3: Clean Architecture + DDD, monólito modular** ([ADR 0001](adr/0001-arquitetura.md)). Stack em [ADR 0002](adr/0002-stack.md).

## C4 nível 1 — contexto

```mermaid
flowchart TB
    cli([Cliente PF/PJ]) -- Telegram --> TG[Telegram]
    ent([Entregador]) -- Telegram + Mini App --> TG
    ven([Vendedor]) -- Telegram --> TG
    eq([Master · Gestor · Cozinha]) -- navegador --> PAINEL
    lead([Visitante]) -- navegador --> PAINEL
    TG <-- webhook / Bot API --> WB[[WB Delivery]]
    PAINEL[Painel web] --> WB
    WB --> GEO[BrasilAPI/ViaCEP + Geoapify]
    WB -. Fase 3 .-> MP[Mercado Pago]
```

## C4 nível 2 — containers

```mermaid
flowchart LR
    subgraph CF[Cloudflare Pages]
        FE[React SPA<br/>painel · /cadastro · /mini/hodometro]
    end
    subgraph R[Render — Web Service]
        API[FastAPI<br/>/api/v1 · /telegram/webhook · /webhooks/mercadopago]
        W[worker da outbox<br/>mesma imagem, tarefa em background]
    end
    subgraph S[Supabase]
        PG[(Postgres<br/>RLS · triggers · pg_cron)]
        AUTH[Auth]
        RT[Realtime]
        ST[Storage<br/>comprovantes, QR]
    end
    TG[Telegram Bot API]
    FE -- HTTPS JWT --> API
    FE -- login --> AUTH
    FE -- assina mudanças --> RT
    API -- SQL / transação --> PG
    API -- upload/URL assinada --> ST
    W -- lê outbox --> PG
    W -- sendMessage --> TG
    TG -- webhook --> API
    RT --- PG
```

## Estrutura de pastas (alvo)

```
backend/
├── src/wb/
│   ├── main.py                  # composição: monta FastAPI, injeta repositórios e adaptadores
│   ├── cli.py                   # wb bootstrap-master, wb seed, wb set-webhook
│   ├── shared_kernel/           # Money, Quantity, Phone, Cpf/Cnpj, Address, GeoPoint, Actor, StateMachine
│   ├── platform/                # infra comum: db (UnitOfWork), outbox, telegram, storage, geocoder, clock, auth
│   ├── contexts/
│   │   └── <access|customers|catalog|inventory|production|orders|delivery|finance|fleet|settings>/
│   │       ├── domain/          # entidades, VOs, agregados, eventos, ports — ZERO import de framework
│   │       ├── application/     # casos de uso (1 arquivo cada) + DTOs + políticas de permissão
│   │       ├── infrastructure/  # repositórios SQL, adaptadores externos
│   │       └── api/             # routers e schemas FastAPI (finos)
│   ├── bot/                     # aiogram: dispatcher, FSM, teclados, handlers → chamam application/
│   └── workers/                 # outbox → Telegram/Realtime; consumidores de eventos
├── tests/
│   ├── unit/                    # domínio e casos de uso com repositórios em memória
│   ├── integration/             # repositórios e API contra Postgres real (migrations aplicadas)
│   └── bot/                     # handlers com updates simulados
└── pyproject.toml
frontend/src/
├── app/                         # rotas, providers, layout
├── features/<pedidos|kds|expedicao|clientes|produtos|estoque|producao|financeiro|frota|config|cadastro-publico|hodometro>/
├── components/ui/               # base do design system
├── design/                      # tokens (cores, tipo, espaço, raio, sombra, motion)
└── lib/                         # api client, supabase (auth/realtime), formatadores BR
supabase/
├── migrations/                  # SQL versionado (RLS em toda tabela desde a 1ª)
├── seed.sql                     # dados falsos realistas (salgados, Belém)
└── config.toml
```

## Regra de dependência

```
api / bot  →  application  →  domain  ←  infrastructure
```

- `domain` não importa FastAPI, aiogram, SQLAlchemy, httpx nem Supabase. É Python puro e testável sem banco.
- `application` orquestra: abre a **Unit of Work** (transação), carrega agregados pelos *ports* (interfaces), chama o domínio, salva, grava eventos na outbox e faz commit.
- `infrastructure` implementa os ports (SQL com SQLAlchemy Core + asyncpg; Geoapify; Telegram; Storage).
- Um contexto chama outro **só pela `application`** do outro (ex.: `orders` → `finance.open_receivable`), recebendo a mesma Unit of Work quando a RN exige atomicidade.
- O revisor de arquitetura (`.claude/agents/revisor-arquitetura.md`) e o teste `backend/tests/architecture/test_dependency_rule.py` (análise de imports por AST) garantem isso no CI.

## Fluxo principal (pedido pelo bot)

1. Telegram → `POST /telegram/webhook` (segredo validado, `update_id` deduplicado).
2. `bot/` carrega `sessoes_bot`, resolve o `Actor` e roteia pelo estado.
3. Na confirmação: `orders.application.confirm_order(actor, cart)`.
4. A Unit of Work abre a transação: `Order` (domínio) valida itens, congela preços e calcula o frete com `GeoPoint.distance_km` → repositório salva → `finance.open_receivable` → `historico_estados` (P02) → outbox (`PedidoConfirmado`) → COMMIT.
5. O Realtime entrega o INSERT ao painel; o worker da outbox envia a confirmação/nota PIX ao cliente.

## Transações e concorrência

- Unit of Work por caso de uso; isolamento `READ COMMITTED`, com `SELECT … FOR UPDATE` em lotes (PEPS), saldo de estoque, entrega (primeiro aceite) e recebimento (aprovação/webhook).
- Aceite de corrida: `UPDATE controle_entrega SET entregador_id = $1 WHERE id = $2 AND entregador_id IS NULL` (vence quem chegar primeiro).
- Idempotência: `update_id` do Telegram, `codigo_transacao_gateway`, UNIQUE de origem no extrato.

## Segurança (resumo — detalhes em [seguranca.md](seguranca.md))
JWT do Supabase validado na API (JWKS); escopo `web_panel` só para Master/Gestor/Cozinha; RLS em todas as tabelas; segredos só em variáveis de ambiente; webhook do Telegram com *secret token*; `initData` do Mini App validado por HMAC; rate limit e Turnstile no `/cadastro`; CORS restrito ao domínio do painel.

## Ambientes

| Ambiente | Banco | API | Frontend | Bot |
|---|---|---|---|---|
| local | Supabase CLI (Docker) | `uvicorn --reload` | `vite` | **@wbdeliverytest_bot** em long polling |
| teste | projeto Supabase `wb-teste` | Render (serviço de teste) | Pages preview | **@wbdeliverytest_bot** via webhook |
| produção | projeto Supabase `wb-prod` | Render Starter | Pages produção | bot de produção (a criar no lançamento) via webhook |

> Um bot só aceita **um modo por vez**: com webhook ativo, o long polling (`getUpdates`) falha. Para rodar local com o @wbdeliverytest_bot enquanto o ambiente de teste estiver no ar, o `just dev` chama `deleteWebhook` e o `wb set-webhook` restaura o webhook depois. Se isso atrapalhar, crie um segundo bot só para a máquina local.
