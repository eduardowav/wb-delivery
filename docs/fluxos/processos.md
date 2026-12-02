# Processos ponta a ponta

São os 9 processos da doc original (cadastro de colaborador, fornecedor, cliente, veículo, compras, manufatura e estoque, venda, entrega, gerenciamento), mais bootstrap e hodômetro. ⚛ = uma transação só.

## Bootstrap do Master

```mermaid
sequenceDiagram
    actor Dono
    participant CLI as wb bootstrap-master (CLI)
    participant DB as Postgres
    participant Bot
    Dono->>CLI: nome, CPF, telefone, e-mail
    CLI->>DB: existe MASTER? (índice único parcial)
    alt já existe
        CLI-->>Dono: erro, nada criado
    else
        CLI->>DB: INSERT colaborador MASTER (chat_id NULL) + convite Supabase Auth
        Dono->>Bot: /setup_master + contato nativo
        Bot->>DB: telefone = MASTER? user_id = from.id?
        Bot->>DB: grava telegram_chat_id (MASTER_ATIVO) + log_sistema
        Bot-->>Dono: ✅ Master ativo + link do painel
    end
```
Depois disso, o Master entra no painel, preenche as **Configurações** (sede geocodificada, PIX, frete, horário) e cadastra a equipe.

## 1. Cadastro e homologação de colaborador
1. Master/Gestor cadastra no painel (CPF, nome, telefone, função, jornada, salário). `telegram_chat_id = NULL`. Se a função tem painel, o sistema envia convite por e-mail (Supabase Auth).
2. O colaborador abre o bot → `/start` → **📱 Compartilhar meu número**.
3. API: `contact.user_id == from.id` → telefone normalizado → colaborador `ATIVO` com esse telefone → grava `telegram_chat_id`, `homologado_em`; `log_sistema`.
4. Sucesso: mensagem T2 + menu da função. Falha: mensagem T3, nada é gravado.
5. Desligamento: status `INATIVO` no painel → o próximo update daquele chat é negado.

## 2. Cadastro de fornecedor
Painel → dados + endereço (RN19) + grade de horários (RN03: data e usuário automáticos). CNPJ/CPF único e válido (RN01).

## 3. Cadastro de cliente
Três portas, uma máquina ([maquinas-de-estado.md](../dominio/maquinas-de-estado.md#máquina-de-cadastro-t01t11)):
- **Web** (`/cadastro`) → T01 → o cliente abre o bot com o mesmo telefone → T02 → coleta (T04) → T05.
- **Direto no bot** → T03 → T04… → T05.
- **Vendedor no bot / Gestor no painel** iniciam o lead (T01, canal do operador) e o cliente conclui com o próprio Telegram.

Perfil faturado: depois do `cliente_ativo`, o Gestor/Master altera o `perfil_comercial` no painel.

## 4. Cadastro de veículo
Painel (Master/Gestor) → placa normalizada e única → entregador responsável precisa ser ENTREGADOR ATIVO → INSERT `ativo_disponivel` + `log_sistema` (`CADASTRO_VEICULO`). Entregador e clientes recebem 403 em qualquer rota de frota.

## 5. Compras de produtos e insumos ⚛ (RN05, RN08, RN13)
```mermaid
sequenceDiagram
    actor G as Gestor
    participant API
    participant DB as Postgres
    G->>API: POST /inventory/entries (fornecedor, NF, produto, qtd, custo/total, validade)
    API->>DB: BEGIN
    API->>DB: INSERT entradas_estoque (custo_unitario congelado, status disponivel)
    API->>DB: UPDATE precificacao_e_estoque (+qtd; custo_unitario = deste lote)
    API->>DB: INSERT financeiro_pagamentos (COMPRA_INSUMOS, A_PAGAR, venc. = compra + prazo)
    API->>DB: INSERT outbox (CustoDeInsumoAlterado, EstoqueAlterado)
    API->>DB: COMMIT
    API-->>G: 201 + aviso se ainda abaixo do mínimo
    Note over API,DB: worker: recalcula custo dos manufaturados que usam o insumo (RN04)
```

## 6. Manufatura e estoque
- **OP antecipada** (RN07) ⚛: Gestor/Cozinha cria (simula custo e lotes) → conclui → PEPS nos insumos com `FOR UPDATE` → `insumos_consumidos_producao` → custo da OP → soma ao estoque pronto → `log_estoque_manufaturados` (PRODUCAO).
- **Baixa manual** (RN06) ⚛: motivo → PEPS (ou lote indicado) → `estoque_atual` → `log_estoque_manufaturados` (PERDA).
- **Exemplo da doc:** coxinha de frango = 0,080 kg de frango + 0,100 kg de trigo + 0,020 L de óleo. OP de 100 → consome 8 kg + 10 kg + 2 L dos lotes mais antigos.

## 7. Venda
```mermaid
sequenceDiagram
    actor C as Cliente (bot)
    participant Bot
    participant API as Casos de uso
    participant DB as Postgres
    participant P as Painel (Realtime)
    C->>Bot: Novo pedido → itens → pagamento
    Note over Bot: carrinho em sessoes_bot.payload_temp (P01)
    C->>Bot: Confirmar
    Bot->>API: orders.confirm_order
    API->>DB: BEGIN · pedido + itens (preço congelado RN09) · frete RN20 · recebimento RN12 · historico P02 · outbox · COMMIT
    DB-->>P: Realtime: novo card + alerta sonoro
    alt PIX
        API->>Bot: nota de cobrança + BR Code (P03, RN22.2)
        C->>Bot: comprovante
        Bot->>API: finance.submit_receipt (Storage, AGUARDANDO_CONFERENCIA)
        P->>API: Master aprova → PAGO, extrato RN14, P04
    end
    P->>API: Cozinha: Iniciar produção (P05/P05b)
    API->>DB: BEGIN · trava RN10 · baixa revenda/estoque pronto · OP automática + PEPS · COMMIT
    P->>API: Concluir preparo (P05c) → pronto_para_entrega
```

## 8. Entrega
```mermaid
sequenceDiagram
    participant P as Painel (Cozinha)
    participant API
    participant E as Entregador (bot)
    participant C as Cliente (bot)
    P->>API: Despachar (P06)
    API->>API: CSP A123 · tempo estimado · controle_entrega aguardando_aceite
    API-->>C: "a caminho em ~N min, código A123" (RN11.2)
    API-->>E: card da corrida (todos ativos ou o escolhido)
    E->>API: Aceitar + veículo (primeiro aceite trava; veículo em_rota)
    E->>API: Rota → Confirmar entrega → digita A123 → nome do recebedor
    alt CSP correto
        API->>API: ⚛ entrega entregue · pedido concluido (P07) · recebimento PAGO se pago na entrega (RN14) · log_entregas (distância estática)
        API-->>C: "Pedido entregue! 🎉"
    else Estornar + motivo
        API->>API: ⚛ entrega estornada · pedido retido_logistica (P07b) · log_entregas
        API-->>P: alerta vermelho (Realtime) + Telegram do Gestor
    end
```

## 9. Gerenciamento
- **Cancelamento** (RN11/RN11.1) ⚛: perfil e estado → recebimento CANCELADO/ESTORNADO (+ contra-lançamento) → devolução de estoque → entrega cancelada → `log_pedidos` + `historico_estados` P08.
- **Financeiro:** despesas manuais, liquidação (RN14), extrato, fechamento de entregadores (valor em mãos por turno), faturas de clientes faturados (vencimento no fim do período).
- **Frota:** gasto (RN15) ⚛, relatório Cep (RN16).
- **Configurações:** alteração → validação (CNPJ, taxas ≥ 0, horários) → UPDATE + `log_sistema` (`ALTERACAO_CONFIGURACOES_GLOBAIS`) → o bot lê os novos valores na próxima mensagem.

## 10. Hodômetro GPS (Mini App) — Fase 3
```mermaid
sequenceDiagram
    actor E as Entregador
    participant MA as Mini App (dentro do Telegram)
    participant API
    participant DB
    E->>MA: abre 🧭 Hodômetro
    MA->>API: initData assinado → valida → ENTREGADOR ATIVO
    E->>MA: escolhe veículo, confirma km do painel → Iniciar viagem
    MA->>API: POST /fleet/trips (hodometro_inicial)
    loop a cada 30 s (com o app aberto)
        MA->>MA: LocationManager → descarta precisão > 20 m e salto < 15 m
        MA->>API: POST posição atual (frota_posicao_atual)
        MA->>MA: guarda ponto no IndexedDB
    end
    MA->>API: a cada 2–5 min e ao finalizar: lote de pontos (frota_rastreio)
    E->>MA: Finalizar viagem
    API->>DB: distância = Haversine dos pontos válidos · hodometro_final · odometro_atual do veículo
```
Limitação conhecida: o Mini App precisa ficar **aberto** (o Telegram não roda em segundo plano). Recomendação para o entregador: celular no suporte, tela ligada e carregando, a mesma orientação do app original. Alternativa futura: localização ao vivo do Telegram ([ADR 0005](../adr/0005-mini-app-hodometro.md)).
