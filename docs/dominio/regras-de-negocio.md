# Regras de negócio (RN01–RN23 e RN-HE01–RN-HE12)

O texto das regras segue a documentação v1.1, ajustado às [decisões de consolidação](../decisoes-de-consolidacao.md). Cada regra diz **onde vive** (contexto e caso de uso) e **como é garantida**: pelo domínio (Python, com teste unitário) e/ou pelo banco (constraint/trigger).

> Atomicidade: toda regra marcada com ⚛ roda **numa única transação Postgres**. Se qualquer passo falhar, nada é gravado (rollback).

## 1. Validações cadastrais

### RN01 — Unicidade e algoritmo de documentos
`cpf_colaborador`, `clientes.cpf_cnpj` e `fornecedores.cpf_cnpj` são UNIQUE. Antes de gravar, o sistema valida o dígito verificador de CPF (11) ou CNPJ (14). Duplicado ou inválido é rejeitado com mensagem clara.
- **Domínio:** value objects `Cpf`, `Cnpj`, `TaxId` (`shared_kernel`). O `Cnpj` aceita também o **CNPJ alfanumérico** da Receita Federal (em vigor desde jul/2026: 12 caracteres `[0-9A-Z]` + 2 DVs numéricos), que cabe no mesmo `varchar(14)`.
- **Banco:** UNIQUE + CHECK de tamanho e só dígitos.

### RN02 — Sanitização e formatos
- E-mail: formato `x@dominio.tld` (value object `Email`).
- Telefone: remove `( ) - espaço +`, guarda só dígitos **com DDI 55** ([D31](../decisoes-de-consolidacao.md)) (value object `Phone`).
- Dinheiro: `numeric`; a tela aceita vírgula ("1.250,50") e converte.
- Datas: entrada DD/MM/AAAA, armazenamento ISO.

### RN03 — Horários de fornecedor e auditoria
Os dias de funcionamento são escolhidos por checkbox. Ao salvar, o sistema grava `ultima_atualizacao = now()` e `quem_atualizou = usuário da sessão`. **Nunca vem do formulário.**

## 2. Produção, custos e estoque

### RN04 — Custo do manufaturado é calculado
`custo_unitario` de produto MANUFATURADO **não pode ser digitado**:

```
custo_pai = Σ (quantidade_necessaria_i × custo_unitario_atual_insumo_i)
```

Recalcula quando: entra lote novo de um insumo da ficha (RN05), ou a ficha técnica muda. Insumos com `controla_estoque = false` (rateio virtual) entram no custo, mas não geram baixa.
- **Domínio:** `catalog.application.recalculate_manufactured_cost`, disparado pelo evento `CustoDeInsumoAlterado`.

### RN05 — Custo histórico congelado por lote ⚛
Ao registrar uma entrada, `custo_unitario = valor_total_compra ÷ quantidade_adquirida` é gravado **imutável** no lote. O custo geral em `precificacao_e_estoque` passa a ser o da última compra (base da RN04). É **proibido** alterar retroativamente lotes passados e `insumos_consumidos_producao`.
- **Banco:** trigger impede `UPDATE` de `custo_unitario` em `entradas_estoque`.

### RN06 — Baixas manuais (desperdício e consumo indireto) ⚛
Óleo, gás, hortaliças, luvas e similares não baixam por unidade vendida. A baixa é lançada em `baixas_estoque` com motivo (VENCIMENTO, DESCARTE_PROCESSO, QUEBRA_ESTRAGOU, CONSUMO_INTERNO); o sistema subtrai de `estoque_atual` e **consome lotes por PEPS** ([D25](../decisoes-de-consolidacao.md)). O custo unitário não muda.

### RN07 — Ordem de Produção e PEPS ⚛
Ao concluir uma OP (`registro_producao`):
1. **Soma** a quantidade produzida ao `estoque_atual` do manufaturado (só para OP **antecipada**, sem pedido; a OP automática do pedido já sai reservada para ele — [D10](../decisoes-de-consolidacao.md)).
2. Lê a ficha técnica e calcula o total de cada insumo (`quantidade_necessaria × quantidade_produzida`).
3. Baixa cada insumo por **PEPS**: lotes `disponivel`, não vencidos, ordenados por `data_compra, id`, com `SELECT … FOR UPDATE` (impede duas baixas simultâneas no mesmo lote).
4. Grava cada consumo em `insumos_consumidos_producao` (lote, quantidade, custo do lote).
5. `custo_producao_total = Σ consumos + custo operacional`; `custo_unitario_producao = total ÷ quantidade`.

Se faltar saldo em qualquer insumo: **rollback** e erro `ESTOQUE_INSUFICIENTE` com a lista do que falta.

### RN08 — Alerta de reposição crítica
Sempre que `estoque_atual` muda: se `estoque_atual ≤ estoque_minimo`, o produto fica sinalizado (`alerta_estoque`, coluna gerada), aparece em vermelho no painel e gera notificação `ESTOQUE_BAIXO` para Gestor/Master.

## 3. Comercial e logística

### RN09 — Totalização dinâmica e preço congelado ⚛
`valor_total` é sempre calculado:

```
subtotal_item = quantidade × preco_unitario_venda
valor_total   = Σ subtotal_item + taxa_entrega
```

`preco_unitario_venda` é copiado de `precificacao_e_estoque.preco_venda` **no momento da inclusão** do item e nunca mais muda. O agregado `Pedido` recalcula a cada inclusão/remoção/alteração de item; um CHECK/trigger no banco confere `valor_total = subtotal_itens + taxa_entrega`.

### RN10 — Trava financeira e baixa por tipo ao iniciar produção ⚛
Na transição para `pedido_em_producao` (P05 ou P05b):

**Trava financeira.** Só passa se:
- `status_recebimento = PAGO`; **ou**
- `forma_pagamento ∈ {DINHEIRO, CREDITO, DEBITO}` (pago na entrega); **ou**
- `forma_pagamento = FATURADO` **e** o cliente tem `perfil_comercial` faturado aprovado ([D11](../decisoes-de-consolidacao.md)).

Caso contrário: erro `PAGAMENTO_PENDENTE` (HTTP 409) e a cozinha não produz.

**Baixa por item:**
- **COMPRADO vendável (revenda):** subtrai de `estoque_atual` e consome lotes por PEPS.
- **MANUFATURADO:** ([D10](../decisoes-de-consolidacao.md))
  1. Consome primeiro o **estoque pronto** do manufaturado (de OP antecipada) até onde houver.
  2. Para o que faltar, cria uma **OP automática** (`registro_producao` com `pedido_id`) e executa a RN07 sobre os insumos (PEPS + `insumos_consumidos_producao`), sem somar ao estoque pronto.
- Registra cada movimento em `log_estoque_manufaturados`.

Qualquer falta de saldo desfaz **tudo**, inclusive a mudança de status.

### RN11 — Ciclo de vida e segurança do pedido
Só as transições da [máquina de pedidos](maquinas-de-estado.md#máquina-de-pedidos-p01p08) são aceitas. Cancelar:
- de `pedido_em_criacao` até `pedido_em_producao`: perfis com U em pedidos e o próprio cliente;
- de `pedido_pronto_para_entrega`, `pedido_saiu_para_entrega`, `pedido_retido_logistica` ou `pedido_concluido`: **só Master**, com reautenticação. Gera log crítico em `log_pedidos` e `log_sistema`.

### RN11.1 — Estorno em cascata no cancelamento ⚛
Ao cancelar, numa transação:
1. **Financeiro:** recebimento `PENDENTE`/`AGUARDANDO_CONFERENCIA`/`ATRASADO` → `CANCELADO`; se estava `PAGO` → `ESTORNADO` + **contra-lançamento** `DESPESA` no extrato ([D15](../decisoes-de-consolidacao.md)).
2. **Estoque:** se a RN10 já baixou, devolve: revenda volta para `estoque_atual` (novo movimento, sem reabrir lote antigo); manufaturado pronto volta ao estoque pronto; insumos consumidos por OP automática **não voltam** (já viraram comida), viram perda registrada em `log_estoque_manufaturados` (PERDA).
3. **Entrega** ativa → `cancelada`.
4. **Proibido `DELETE`** em `pedidos`: exclusão é sempre lógica.

### RN11.2 — Código de Segurança do Pedido (CSP) ⚛
Ao ir para `pedido_saiu_para_entrega`:
1. Gera o CSP: **uma letra A–Z + 3 dígitos** (ex.: `A123`), com `secrets` (aleatório criptográfico), e grava em `controle_entrega.codigo_entrega`.
2. Calcula distância e tempo estimado até o cliente ([ADR 0004](../adr/0004-geocodificacao.md)).
3. Enfileira para o cliente:

   > "{Nome}, seu pedido está a caminho e estimamos que chegue em **{N} minutos**. Para recebê-lo você precisará informar o código **{CSP}**. Obrigado pela preferência e conte sempre conosco!"

4. A entrega só é concluída se o entregador digitar o CSP correto (P07). Depois de 3 erros, o operador recebe alerta.

## 4. Financeiro integrado

### RN12 — Cobrança automática ao confirmar pedido ⚛
Na P02 (`pedido_confirmado`), o sistema cria a linha em `financeiro_recebimentos`: `valor_cobrado = valor_total`, `status = PENDENTE`, `forma_pagamento` do pedido. O cancelamento (RN11) atualiza junto.

### RN13 — Conta a pagar automática ao entrar estoque ⚛
Registrar uma entrada cria, na mesma transação, a linha em `financeiro_pagamentos`: `COMPRA_INSUMOS`, valor = `valor_total_compra`, `A_PAGAR`, vencimento = `data_compra + fornecedor.prazo_pagamento_dias`, ligada ao lote.

### RN14 — Livro-caixa (regime de caixa) ⚛
Quando um recebimento ou pagamento vira `PAGO`, insere-se **uma** linha imutável em `financeiro_extrato_fluxo` (RECEITA ou DESPESA, `data_caixa = agora`). UNIQUE `(origem_tabela, origem_id)` impede lançamento duplicado.

## 5. Frota

### RN15 — Gasto de frota entra no caixa ⚛
Registrar um `frota_gastos` cria, na mesma transação, o `financeiro_pagamentos` correspondente (categoria mapeada: COMBUSTIVEL → COMBUSTIVEL, MANUTENCAO_* → MANUTENCAO_VEICULO, SEGURO → SEGURO_VEICULO etc.), com o status informado. Se vier `PAGO`, dispara a RN14. Se vier odômetro maior que o atual, atualiza `frota_veiculos.odometro_atual`.

### RN16 — Custo por entrega própria (Cep) e alerta de terceirização
Mensalmente e sob demanda, por veículo e período:

```
Cep = Σ frota_gastos.valor_gasto  ÷  nº de controle_entrega 'entregue' com aquele veiculo_id
```

Se `Cep > custo_terceirizacao_teto`, o painel de frota mostra o alerta "terceirizar sai mais barato". Com o hodômetro ativo, o relatório mostra também **R$/km** e **km/L**.

## 6. Formatos

### RN17 — Padrão BR na tela
Datas em DD/MM/AAAA, dinheiro em `R$ 1.250,50`, aceitando vírgula na digitação. Banco em ISO e ponto decimal. Fuso de exibição: `America/Belem`.

### RN18 — Precisão decimal
Tudo é calculado com `Decimal` no Python ou `numeric` no Postgres, **sem arredondar em etapas intermediárias**. O arredondamento para 2 casas acontece só na exibição ou ao gravar o valor final de dinheiro. É proibido usar `float` para dinheiro e quantidade (há teste que falha se alguém usar).

## 7. Geocodificação

### RN19 — Coordenadas automáticas (clientes, fornecedores, sede)
Ao inserir ou alterar endereço:
1. Normaliza pelo CEP (BrasilAPI → ViaCEP).
2. Geocodifica a string limpa "logradouro, número, bairro, cidade, UF" (Geoapify).
3. Se o resultado for ambíguo ou de baixa confiança: **não salva** e avisa ("Endereço não localizado, confira o número e o bairro"). No bot, oferece **"📍 Enviar minha localização"** (pin nativo); no painel, um mapa para arrastar o pino.
4. Grava lat/long + `origem_coordenada`.
5. **Cópia estática:** no pedido e no `log_entregas`, as coordenadas são copiadas, então mudar de endereço não altera o histórico.

Nunca se grava coordenada zero: sem coordenada não há frete, e sem frete não há pedido de entrega.

## 8. Frete

### RN20 — Frete por raio e km excedente
Ao abrir o pedido (bot ou painel), calcula a distância em linha reta (Haversine) entre a sede e o endereço de entrega:

```
se distancia ≤ frete_km_isento:   taxa = 0,00
senão:                            taxa = frete_taxa_base + (distancia − frete_km_isento) × frete_valor_km_excedente
se distancia > raio_entrega_max_km: pedido de ENTREGA recusado (só RETIRADA_BALCAO)
```

Exemplos com os padrões (5 km, R$ 5,00 base, R$ 1,00/km): 4,3 km → R$ 0,00; 8,5 km → 5,00 + 3,5 × 1,00 = **R$ 8,50**. Esses dois casos viram teste unitário.

## 9. Pagamentos

### RN21 — Conciliação automática via gateway (Fase 3)
`status_recebimento` aceita atualização por webhook (Mercado Pago). Na notificação com `codigo_transacao_gateway`: valida a assinatura, localiza a cobrança, marca `PAGO` com `data_pagamento = agora`, dispara a RN14 e a P04 (libera produção). Processamento **idempotente**: o mesmo evento duas vezes não paga duas vezes.

### RN22 — PIX dinâmico (Fase 3)
Com gateway: na RN12 com forma PIX, gera cobrança com valor exato e validade; preenche `pix_copia_e_cola` e `pix_qr_code_url`; o bot mostra o QR e o botão "Copiar código PIX".

### RN22.2 — Nota de cobrança e BR Code estático (fase atual)
Sem banco/gateway: na P03 (`nota_gerada`), o sistema monta a **nota de cobrança** (número do pedido, itens, total) e um **BR Code** (padrão EMV do Banco Central) com chave PIX da sede, nome, cidade **e o valor do pedido**. Gera o QR localmente (biblioteca `qrcode`) e envia pelo bot:

> "Escaneie o QR Code ou use a chave PIX {chave}. O valor exato deste pedido é **R$ {total}**. Depois envie aqui o comprovante."

Em seguida ativa a RN23.

### RN23 — Comprovante e conferência visual
O cliente envia foto/PDF do comprovante pelo bot. O arquivo vai para o bucket privado `comprovantes` (Supabase Storage); `comprovante_url` guarda o caminho e o status vira `AGUARDANDO_CONFERENCIA`. O painel mostra o ícone 📎 piscando; o Master vê o comprovante ao lado do pedido e clica **Aprovar** (→ `PAGO`, RN14, P04) ou **Recusar** (→ `PENDENTE` e o cliente é avisado).

## 10. Integridade dos logs

### Diretriz de log logístico
`log_entregas.distancia_km` guarda o **número** calculado na hora da conclusão/estorno, nunca uma fórmula ou referência viva. Mudar a sede não altera o histórico.

## 11. Histórico de estados (RN-HE)

| RN | Regra | Garantia |
|---|---|---|
| RN-HE01 | `historico_estados` é append-only; correção = novo registro com `sucesso = false` e `motivo_falha` | trigger bloqueia UPDATE/DELETE |
| RN-HE02 | `data_hora_evento` sempre do servidor | `default now()`; a coluna não é aceita na API |
| RN-HE03 | Tentativas bloqueadas (T09) também são gravadas, com `sucesso = false` | caso de uso grava antes de responder 409 |
| RN-HE04 | `maquina ∈ {CADASTRO, PEDIDO}` | enum |
| RN-HE05 | `estado_novo` pertence à máquina indicada | domínio (`StateMachine.validate`) + CHECK |
| RN-HE06 | `estado_anterior = estado_novo` só na T04; senão `sucesso = false`, `ESTADO_SEM_MUDANCA` | domínio |
| RN-HE07 | T11 exige `executor_id` de MASTER ou GESTOR ativo | domínio + CHECK |
| RN-HE08 | `duracao_estado_minutos` = agora − último evento com sucesso da mesma entidade/máquina; 0 se não houver | calculado no INSERT |
| RN-HE09 | Esse valor alimenta tempo médio de cadastro e gargalos de pedido; nunca é recalculado | append-only |
| RN-HE10 | Conversão de lead = entidades que chegaram a `cliente_ativo` ÷ leads criados | view `vw_conversao_leads` |
| RN-HE11 | Funil de abandono: T04 agrupado por `dados_contexto.campo_coletado` | view `vw_funil_cadastro` |
| RN-HE12 | Tentativas de fraude: `sucesso = false AND transicao_id = 'T09'` por dia | view `vw_tentativas_fraude` |

## Matriz RN × contexto

| RN | Contexto / caso de uso |
|---|---|
| RN01, RN02 | `shared_kernel` (value objects) + `access`, `customers`, `inventory` |
| RN03 | `inventory.update_supplier_hours` |
| RN04 | `catalog.recalculate_manufactured_cost` |
| RN05, RN13 | `inventory.register_stock_entry` → `finance.open_payable` |
| RN06 | `inventory.register_write_off` |
| RN07 | `production.complete_production_order` (+ `inventory.consume_fifo`) |
| RN08 | `inventory` (evento `EstoqueAlterado`) |
| RN09 | agregado `orders.Order` |
| RN10 | `orders.start_production` (+ `production`, `inventory`) |
| RN11, RN11.1 | `orders.cancel_order` (+ `finance`, `inventory`, `delivery`) |
| RN11.2 | `delivery.dispatch_delivery` |
| RN12 | `orders.confirm_order` → `finance.open_receivable` |
| RN14 | `finance.settle_receivable` / `finance.settle_payable` |
| RN15, RN16 | `fleet.register_expense`, `fleet.cost_per_delivery_report` |
| RN17, RN18 | convenção global (apresentação e `Decimal`) |
| RN19 | `shared` porta `Geocoder` + `customers`, `inventory`, `settings` |
| RN20 | `orders.quote_delivery_fee` |
| RN21, RN22 | `finance` + adaptador Mercado Pago (Fase 3) |
| RN22.2 | `finance.issue_charge_note` (adaptador `PixBrCode`) |
| RN23 | `finance.submit_receipt` / `finance.review_receipt` |
| RN-HE* | `shared` porta `StateHistory` + máquinas em `customers` e `orders` |
