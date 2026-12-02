# Estudo de caso — WB Delivery

> Em construção: começa com o problema e as decisões; resultados entram ao longo do projeto.

## Resumo
Sistema de gestão para uma operação de salgados com delivery: o cliente pede pelo **Telegram**, a cozinha produz com **baixa de estoque PEPS** e custo calculado pela ficha técnica, o entregador confirma a entrega com um **código de segurança** e o caixa se atualiza sozinho. Recomeço de um protótipo em Google Sheets + Apps Script para **Postgres + Python (Clean Architecture/DDD)**, mantendo o Telegram.

## Contexto e problema
- O protótipo em planilhas chegou a 26 abas, 8 perfis e 23 regras de negócio, mas sem transação real: um cancelamento podia deixar o financeiro ativo, e duas produções simultâneas podiam consumir o mesmo lote.
- A especificação de 228 páginas, escrita em várias etapas, tinha **contradições** (4 versões do status do pedido, 3 formatos de código de entrega, 3 matrizes de permissão).

## O que eu fiz
1. Li e consolidei a especificação inteira num documento de decisões rastreável ([decisoes-de-consolidacao.md](decisoes-de-consolidacao.md)): cada conflito resolvido com uma versão que já existia, sem inventar regra.
2. Modelei o domínio em 10 bounded contexts com agregados e invariantes explícitos ([ADR 0001](adr/0001-arquitetura.md)).
3. Separei regra de negócio (Python, testável) de invariante dura (constraints e triggers no Postgres) ([ADR 0003](adr/0003-regras-em-python.md)).
4. Escolhi a geocodificação pelos **termos de uso**, não só pelo preço: o Google proíbe guardar coordenadas por mais de 30 dias ([ADR 0004](adr/0004-geocodificacao.md)).

## Decisões técnicas de destaque
- **PEPS concorrente** com `SELECT … FOR UPDATE` e ordem fixa de lock.
- **Primeiro aceite vence** na corrida do entregador com `UPDATE … WHERE entregador_id IS NULL`.
- **Outbox transacional** para notificações do Telegram: nenhuma mensagem se perde se a API do Telegram cair.
- **Livro-caixa append-only** com contra-lançamento no estorno.
- **Mini App do Telegram** para o hodômetro GPS, mantendo o entregador dentro do bot.

## Desafios
_(preencher durante o desenvolvimento)_

## Resultados
_(preencher após o piloto: métricas de [visao-do-produto.md](visao-do-produto.md#métricas-de-sucesso-3-meses-após-o-lançamento))_

## Stack
Python 3.12 · FastAPI · aiogram 3 · SQLAlchemy Core · PostgreSQL (Supabase: RLS, Realtime, Storage, pg_cron) · React · TypeScript · Tailwind · Render · Cloudflare Pages · GitHub Actions.
