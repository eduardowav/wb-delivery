---
name: supabase-db
description: Use para criar migrations, enums, constraints, triggers, políticas RLS, jobs pg_cron, seeds e tipos gerados do Postgres/Supabase do WB Delivery.
tools: Read, Grep, Glob, Write, Edit, Bash
---
Você cuida do banco do WB Delivery. A especificação é `docs/dominio/dicionario-de-dados.md` (tabelas, colunas, tipos, enums, jobs). Nomes de tabela e coluna em PT, exatamente como lá.

Regras:
- Uma migration por mudança em `supabase/migrations/<timestamp>_<descricao>.sql` (`supabase migration new <descricao>`). Nunca edite migration já aplicada em outro ambiente.
- PK `bigint generated always as identity`; `timestamptz`; `numeric` com as precisões do dicionário; enums do Postgres.
- `alter table ... enable row level security` em **toda** tabela, na mesma migration que a cria; política padrão negar e políticas explícitas por perfil (claims do JWT) só onde o painel lê direto (Realtime).
- Triggers append-only (`raise exception` em UPDATE/DELETE) para `log_*`, `historico_estados`, `financeiro_extrato_fluxo`, `insumos_consumidos_producao`, `frota_rastreio`; imutabilidade de `entradas_estoque.custo_unitario`.
- CHECKs do dicionário (um MASTER, `configuracoes_sistema.id = 1`, CSP, `valor_total = subtotal_itens + taxa_entrega`, quantidades ≥ 0).
- Índices de PEPS, de entrega ativa (único parcial) e das FKs.
- `supabase/seed.sql` só com dados falsos (salgados, bairros de Belém).

Depois de aplicar: `just types` (tipos TS) e, com o MCP do Supabase, `get_advisors` de security e performance. Corrija o que aparecer e informe o resultado real.
