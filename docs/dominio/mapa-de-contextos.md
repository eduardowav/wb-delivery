# Mapa de contextos (bounded contexts)

Monólito modular: **um deploy, um banco, fronteiras claras**. Cada contexto tem `domain/`, `application/`, `infrastructure/` e `api/`. Um contexto nunca importa o `domain` de outro: conversa por **caso de uso público** (chamada síncrona dentro da mesma transação, quando a regra exige atomicidade) ou por **evento de domínio** (quando a reação pode ser assíncrona).

```mermaid
flowchart LR
    subgraph Entradas
        BOT[Bot Telegram<br/>webhook + FSM]
        API[API REST<br/>painel / Mini App / lead]
    end

    ACC[access<br/>equipe, perfis, homologação]
    CUS[customers<br/>clientes, leads, T01–T11]
    CAT[catalog<br/>produtos, ficha, preço]
    INV[inventory<br/>fornecedores, lotes PEPS, baixas]
    PRO[production<br/>OPs]
    ORD[orders<br/>pedidos P01–P08, frete]
    DEL[delivery<br/>entregas, CSP]
    FIN[finance<br/>receber, pagar, caixa, PIX]
    FLE[fleet<br/>veículos, gastos, hodômetro]
    SET[settings<br/>config da empresa]

    BOT --> ACC & CUS & ORD & DEL & FIN & FLE
    API --> ACC & CUS & CAT & INV & PRO & ORD & DEL & FIN & FLE & SET

    ORD -- "RN12 abre recebimento" --> FIN
    ORD -- "RN10 baixa / OP automática" --> PRO
    ORD -- "RN10 baixa revenda" --> INV
    ORD -- "P06 despacha" --> DEL
    PRO -- "RN07 consome PEPS" --> INV
    INV -- "RN13 conta a pagar" --> FIN
    INV -. "evento CustoDeInsumoAlterado (RN04)" .-> CAT
    DEL -. "evento EntregaConcluida / Estornada" .-> ORD
    FIN -. "evento PagamentoConfirmado (P04)" .-> ORD
    FLE -- "RN15 conta a pagar" --> FIN
    DEL -- "Cep RN16 (leitura)" --> FLE
    ORD & CUS & DEL --> SET
```

| Contexto | Responsabilidade | Agregados | Publica eventos | Depende de |
|---|---|---|---|---|
| `access` | colaboradores, perfis, políticas, homologação Telegram, bootstrap do Master | `Employee` | `ColaboradorHomologado`, `ColaboradorDesativado` | — |
| `customers` | clientes, leads, máquina de cadastro, geocodificação de cliente | `Customer` | `ClienteAtivado`, `LeadExpirado`, `ClienteBloqueado` | `settings`, porta `Geocoder` |
| `catalog` | produtos, ficha técnica, precificação, catálogo público | `Product` (com `Recipe` e `Pricing`) | `PrecoAlterado` | — |
| `inventory` | fornecedores, horários, lotes, baixas, PEPS, alertas | `Supplier`, `StockLot`, `StockItem` (saldo) | `EstoqueAlterado`, `EstoqueBaixo`, `CustoDeInsumoAlterado` | `catalog` (leitura) |
| `production` | OPs antecipadas e automáticas | `ProductionOrder` | `ProducaoConcluida` | `inventory`, `catalog` |
| `orders` | pedidos, itens, frete, máquina P01–P08, trava RN10, cancelamento | `Order` | `PedidoConfirmado`, `ProducaoIniciada`, `PedidoCancelado` | `catalog`, `inventory`, `production`, `finance`, `delivery`, `settings` |
| `delivery` | entregas, CSP, aceite, conclusão, estorno | `Delivery` | `EntregaDespachada`, `EntregaConcluida`, `EntregaEstornada` | `fleet` (veículo), `settings` |
| `finance` | recebimentos, pagamentos, extrato, nota de cobrança, BR Code, comprovante, webhook do gateway | `Receivable`, `Payable`, `CashLedger` | `PagamentoConfirmado` | `settings` |
| `fleet` | veículos, gastos, Cep, viagens e rastreio | `Vehicle`, `Trip` | `GastoRegistrado` | `finance` |
| `settings` | configurações e horário de operação | `Settings` | `ConfiguracaoAlterada` | porta `Geocoder` |

**Shared kernel** (`shared_kernel/`): `Money`, `Quantity`, `Phone`, `Email`, `Cpf`, `Cnpj`, `TaxId`, `Address`, `GeoPoint` (com Haversine), `Actor`, `Role`, `StateMachine` genérica e a porta `StateHistory`. **Infra compartilhada** (`platform/`): unidade de trabalho (transação), outbox, cliente Telegram, Storage, Geocoder, relógio.

## Por que a chamada é síncrona onde é

RN10, RN11.1, RN12, RN13 e RN15 exigem "tudo ou nada". Por isso `orders` chama `finance.open_receivable(...)` **dentro da mesma Unit of Work** em vez de publicar um evento para depois. Eventos assíncronos (via outbox) ficam para reações que podem atrasar alguns segundos sem quebrar regra: recalcular custo (RN04), notificar no Telegram, atualizar o painel.
