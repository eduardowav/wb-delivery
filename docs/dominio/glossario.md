# Glossário — linguagem ubíqua

O banco usa os nomes da documentação original (PT). O código Python/TS usa inglês. Esta tabela é a ponte: **use exatamente estes nomes**.

| Termo do negócio (PT) | No código (EN) | Tabela / coluna | Definição |
|---|---|---|---|
| Colaborador | `Employee` | `colaboradores` | Pessoa da equipe com função/perfil |
| Função / Perfil | `Role` | `funcao` / `perfil` | MASTER, GESTOR, COZINHA, VENDEDOR, AJUDANTE, ENTREGADOR (+ perfis de cliente) |
| Homologação | `TelegramLinking` / `link_telegram` | `telegram_chat_id`, `homologado_em` | Vínculo do Telegram ao cadastro por contato nativo |
| Contato nativo | `SharedContact` | — | Botão "Compartilhar meu número" (`request_contact`); `contact.user_id` precisa ser igual a `from.id` |
| Cliente | `Customer` | `clientes` | PF ou PJ que compra |
| Lead | `Lead` (estado de `Customer`) | `estado_cadastro = lead_*` | Cadastro iniciado e ainda não concluído |
| Estado de cadastro | `RegistrationState` | `estado_cadastro` | Máquina T01–T11 |
| Perfil comercial | `BillingProfile` | `perfil_comercial` | PRE_PAGO, FATURADO_QUINZENAL, FATURADO_MENSAL |
| Fornecedor | `Supplier` | `fornecedores` | |
| Horário de funcionamento | `SupplierHours` | `horario_fornecedores` | |
| Produto | `Product` | `produtos` | Item comprado ou manufaturado |
| Comprado | `ProductType.PURCHASED` | `tipo_produto = COMPRADO` | Vem de fornecedor |
| Manufaturado | `ProductType.MANUFACTURED` | `MANUFATURADO` | Fabricado na cozinha por ficha técnica |
| Vendável | `is_sellable` | `vendavel` | Aparece no catálogo do bot |
| Insumo | `Ingredient` | COMPRADO não vendável | Matéria-prima |
| Revenda | `ResaleItem` | COMPRADO vendável | Ex.: refrigerante lata |
| Ficha técnica | `Recipe` / `RecipeLine` | `composicao_manufaturados` | Quanto de cada insumo vai em 1 unidade |
| Precificação | `Pricing` | `precificacao_e_estoque` | Custo, margem, preço e saldo do produto |
| Estoque atual / mínimo | `on_hand` / `min_stock` | `estoque_atual` / `estoque_minimo` | |
| Alerta de estoque | `LowStockAlert` | `alerta_estoque` | RN08 |
| Lote | `StockLot` | `entradas_estoque` | Uma compra com custo congelado; unidade do PEPS |
| PEPS | `fifo` | — | Primeiro que Entra, Primeiro que Sai (RN07) |
| Baixa | `WriteOff` | `baixas_estoque` | Saída por perda, vencimento ou consumo interno (RN06) |
| Ordem de Produção (OP) | `ProductionOrder` | `registro_producao` | Fabricação de um lote de manufaturado |
| OP automática | `ProductionOrder(order_id=…)` | `registro_producao.pedido_id` | OP criada pela RN10 para atender um pedido |
| Insumo consumido | `ConsumedIngredient` | `insumos_consumidos_producao` | Rastro do PEPS por OP |
| Pedido | `Order` | `pedidos` | |
| Item do pedido | `OrderItem` | `itens_pedido` | Com preço congelado |
| Carrinho | `Cart` | `sessoes_bot.payload_temp` | Pedido em criação no bot, ainda fora das tabelas |
| Frete / taxa de entrega | `delivery_fee` | `taxa_entrega` | RN20 |
| Trava financeira | `PaymentGate` | — | RN10 |
| Entrega | `Delivery` | `controle_entrega` | Logística de um pedido |
| CSP | `DeliveryCode` | `codigo_entrega` | Código de Segurança do Pedido: letra + 3 dígitos |
| Despacho | `dispatch` | — | Liberar para entrega (gera CSP) |
| Corrida | `Ride` (visão do entregador) | `controle_entrega` | |
| Estorno de entrega | `DeliveryReturn` | `status_entrega = estornada` | Entrega não concluída, com motivo |
| Retido na logística | `ORDER_HELD` | `pedido_retido_logistica` | Pedido voltou após estorno |
| Recebimento | `Receivable` | `financeiro_recebimentos` | Contas a receber de um pedido |
| Pagamento (despesa) | `Payable` | `financeiro_pagamentos` | Contas a pagar |
| Livro-caixa / extrato | `CashLedgerEntry` | `financeiro_extrato_fluxo` | Movimentação real de dinheiro (RN14) |
| Contra-lançamento | `ReversalEntry` | `origem_tabela = ESTORNO_RECEBIMENTO` | Estorno sem editar o passado |
| Nota de cobrança | `ChargeNote` | — | Resumo + PIX enviado ao cliente |
| BR Code | `PixBrCode` | `pix_copia_e_cola` | Payload EMV do PIX |
| Comprovante | `PaymentReceipt` | `comprovante_url` | RN23 |
| Veículo | `Vehicle` | `frota_veiculos` | |
| Gasto de frota | `FleetExpense` | `frota_gastos` | |
| Cep | `cost_per_delivery` | — | Custo por entrega própria (RN16) |
| Viagem | `Trip` | `frota_viagens` | Sessão do hodômetro |
| Ponto GPS | `TrackPoint` | `frota_rastreio` | |
| Posição atual | `VehiclePosition` | `frota_posicao_atual` | |
| Hodômetro | `odometer` | — | Submódulo de frota |
| Configurações | `Settings` | `configuracoes_sistema` | Linha única |
| Sede | `Headquarters` | `*_sede` | Origem do frete |
| Sessão do bot | `BotSession` | `sessoes_bot` | Estado da conversa por chat |
| Histórico de estados | `StateHistory` | `historico_estados` | Log imutável das máquinas |
| Notificação pendente | `OutboxMessage` | `notificacoes_pendentes` | Mensagem a enviar ao Telegram |
| Mini App | `MiniApp` | — | Página web aberta dentro do Telegram |
| Painel / retaguarda | `admin panel` | — | Frontend web interno |
| KDS | `KitchenDisplay` | — | Tela da fila de produção |
