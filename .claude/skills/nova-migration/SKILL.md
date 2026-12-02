---
name: nova-migration
description: Cria uma migration Supabase do WB Delivery a partir do dicionário de dados, com RLS, constraints, triggers append-only, tipos regenerados e avisos de segurança. Use para qualquer mudança de esquema do banco.
---

# Nova migration

Argumento: o que muda, ex. `pedidos e itens_pedido`.

1. Confira as tabelas em `docs/dominio/dicionario-de-dados.md`. Se a mudança não está lá, atualize o dicionário primeiro (e, se mudar o negócio, registre uma decisão Dxx com o `modelador-dominio`).
2. `supabase migration new <descricao>` e escreva o SQL (agente `supabase-db`): enums, tabela, PK identity, FKs, CHECKs, índices, `enable row level security`, políticas, triggers append-only/imutabilidade, comentários (`comment on column`).
3. `just migrate` (local) e rode os testes de integração do contexto.
4. `just types` para regenerar os tipos TS.
5. Avisos de segurança/performance (`get_advisors` pelo MCP do Supabase) e corrija.
6. Teste de integração novo para cada trigger/constraint crítica (ex.: UPDATE em log falha).
7. Commit `feat(db): <descricao>` junto com o código que usa a tabela.
