# ADR 0001 — Clean Architecture + DDD em monólito modular

- **Status:** aceito
- **Data:** 2026-12-02

## Contexto
O WB Delivery tem 26 tabelas de negócio, 8 perfis com permissões por tabela e campo, 23 regras de negócio (várias atômicas e envolvendo dinheiro: RN10, RN11.1, RN13, RN14, RN15), duas máquinas de estado com log imutável e um algoritmo PEPS sujeito a concorrência. A versão Apps Script concentrava a lógica em módulos `mod_*.gs` sobre planilhas, com "transações simuladas". A tentativa anterior em FastAPI (já descartada) organizou por camada técnica (`endpoints/`, `services/`), com a regra espalhada em RPCs. O projeto também é peça de portfólio para vaga de backend Python.

## Decisão
**Nível 3: Clean Architecture dentro de cada bounded context, em um monólito modular.** São 10 contextos (`access`, `customers`, `catalog`, `inventory`, `production`, `orders`, `delivery`, `finance`, `fleet`, `settings`), cada um com `domain/ application/ infrastructure/ api/`, um `shared_kernel` e uma camada `platform` de infraestrutura comum. O bot do Telegram e a API REST são duas portas de entrada para os mesmos casos de uso.

## Alternativas
- **Nível 2 (módulos com router → service → repository):** mais simples, mas com 23 RNs cruzando contextos a regra acabaria em services gigantes e difíceis de testar sem banco.
- **Regras em PL/pgSQL (RPC no Supabase):** atomicidade natural, mas teste e leitura são piores e o foco do portfólio (Python) se perde. Ver [ADR 0003](0003-regras-em-python.md).
- **Microsserviços:** custo operacional desproporcional para uma operação de delivery local.

## Consequências
- ➕ Cada RN tem dono claro e teste unitário puro; trocar Supabase, Geoapify ou o gateway mexe só em `infrastructure`.
- ➕ O bot e o painel não podem divergir: os dois chamam a mesma `application`.
- ➖ Mais arquivos e cerimônia (ports, DTOs, mapeamento manual de linhas para entidades).
- ➖ Chamadas entre contextos dentro da mesma Unit of Work precisam de disciplina; o teste AST da regra de dependência no CI e o agente `revisor-arquitetura` vigiam isso.

## Gatilho para rever
Se um contexto precisar escalar ou ser implantado separadamente (ex.: rastreio GPS com milhares de pontos por minuto), extraí-lo como serviço. Os eventos da outbox já são o contrato.
