# ADR 0003 — Regras de negócio no domínio Python; banco garante invariantes duras

- **Status:** aceito
- **Data:** 2026-12-02

## Contexto
A doc original pede "trigger de totalização" (RN09), "Stored Procedure ou Service Layer" (RN10) e "uma única transação" (RN11.1). Dá para pôr a regra no banco (PL/pgSQL) ou na aplicação.

## Decisão
- **Regra de negócio = Python** (`domain/` + `application/`): totalização, trava financeira, PEPS, máquinas de estado, frete, CSP, estorno em cascata. Cada caso de uso roda em **uma transação Postgres** (Unit of Work).
- **Banco = invariantes que nunca podem quebrar, mesmo com bug na aplicação:** UNIQUE (CPF/CNPJ, telefone, placa, chat_id, recebimento por pedido, origem no extrato), FK, CHECK (quantidades ≥ 0, `valor_total = subtotal + taxa`, um MASTER, `configuracoes.id = 1`, CSP `^[A-Z][0-9]{3}$`), triggers **append-only** (logs, extrato, histórico, insumos consumidos) e imutabilidade do custo do lote.

## Alternativas
Tudo em PL/pgSQL (RPC): mais atômico "de graça", mas mais difícil de testar, versionar e explicar, e menos vitrine de Python.

## Consequências
- ➕ Testes unitários rápidos para cada RN; o banco segura o que é catastrófico.
- ➖ Algumas regras ficam "duas vezes" (domínio + CHECK); é proposital (defesa em profundidade).
- Concorrência resolvida com `SELECT … FOR UPDATE` nos repositórios (ver [arquitetura.md](../arquitetura.md#transações-e-concorrência)).
