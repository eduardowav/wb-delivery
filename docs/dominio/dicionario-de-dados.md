# Dicionário de dados — PostgreSQL (Supabase)

São as tabelas da documentação v1.1/Mapa v1.2 traduzidas de "aba de planilha" para Postgres. **Nomes de tabelas e colunas seguem a doc original** (com os erros de digitação corrigidos, [D34](../decisoes-de-consolidacao.md)). O código Python usa nomes em inglês; a ponte está no [glossário](glossario.md).

## Convenções

| Item | Regra |
|---|---|
| Chave primária | `id bigint generated always as identity` (a doc chama de `<tabela>_id` em algumas tabelas; o nome da coluna segue a doc) |
| Datas e horas | `timestamptz` gravado em UTC e exibido em `America/Belem` no formato DD/MM/AAAA (RN17). Datas puras usam `date`. **Nenhum timestamp vem do cliente** (RN-HE02) |
| Dinheiro final | `numeric(12,2)` |
| Custo unitário | `numeric(14,6)` (RN18, sem arredondar no meio, [D27](../decisoes-de-consolidacao.md)) |
| Quantidade | `numeric(12,3)` (aceita kg/litro com 3 casas) |
| Coordenadas | `numeric(10,8)` latitude · `numeric(11,8)` longitude |
| `telegram_chat_id` | `bigint`. IDs do Telegram passam de 32 bits; nunca usar `int` |
| Enums | tipos `enum` do Postgres (lista em [Enums](#enums)) |
| Exclusão | **lógica** por status. `DELETE` físico só onde a tabela diz que pode |
| Auditoria | tabelas `log_*`, `historico_estados`, `financeiro_extrato_fluxo` e `insumos_consumidos_producao` são **append-only**: um trigger rejeita `UPDATE` e `DELETE` |
| RLS | ligada em **todas** as tabelas. A API usa conexão de serviço e aplica a matriz de [perfis-e-permissoes.md](perfis-e-permissoes.md); o painel só lê pelo Realtime com políticas por perfil |
| Timestamps padrão | toda tabela de cadastro tem `criado_em timestamptz not null default now()` e `atualizado_em timestamptz` (por trigger) — omitidos abaixo |

## Diagrama (visão geral)

```mermaid
erDiagram
    colaboradores ||--o{ pedidos : "registra"
    colaboradores ||--o{ controle_entrega : "entrega"
    colaboradores ||--o{ frota_veiculos : "responsável"
    clientes ||--o{ pedidos : "faz"
    fornecedores ||--o{ horario_fornecedores : "abre"
    fornecedores ||--o{ produtos : "fornece"
    fornecedores ||--o{ entradas_estoque : "vende"
    produtos ||--|| precificacao_e_estoque : "saldo e preço"
    produtos ||--o{ composicao_manufaturados : "pai/insumo"
    produtos ||--o{ entradas_estoque : "lotes"
    produtos ||--o{ baixas_estoque : "perdas"
    produtos ||--o{ registro_producao : "fabricado"
    registro_producao ||--o{ insumos_consumidos_producao : "consumiu"
    entradas_estoque ||--o{ insumos_consumidos_producao : "lote PEPS"
    pedidos ||--o{ itens_pedido : "contém"
    pedidos ||--o| registro_producao : "OP automática"
    pedidos ||--|| financeiro_recebimentos : "cobra (RN12)"
    pedidos ||--o{ controle_entrega : "entrega"
    entradas_estoque ||--o| financeiro_pagamentos : "conta a pagar (RN13)"
    frota_veiculos ||--o{ frota_gastos : "custa"
    frota_gastos ||--|| financeiro_pagamentos : "conta a pagar (RN15)"
    frota_veiculos ||--o{ frota_viagens : "roda"
    frota_viagens ||--o{ frota_rastreio : "pontos GPS"
    financeiro_recebimentos ||--o{ financeiro_extrato_fluxo : "RN14"
    financeiro_pagamentos ||--o{ financeiro_extrato_fluxo : "RN14"
```

---

## Contexto `access` — Equipe

### 1. `colaboradores`
Cadastro, contrato e custo de todos os colaboradores. A homologação no Telegram preenche o `telegram_chat_id`.

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| colaborador_id | bigint | PK identity | — | |
| cpf_colaborador | varchar(11) | NOT NULL, UNIQUE | — | só dígitos; algoritmo de CPF (RN01) |
| nome_colaborador | varchar(150) | NOT NULL | — | |
| endereco_colaborador | text | NOT NULL | — | |
| telefone_colaborador | varchar(15) | NOT NULL, UNIQUE | — | só dígitos com DDI 55 ([D31](../decisoes-de-consolidacao.md)); chave da homologação |
| telegram_chat_id | bigint | UNIQUE, NULL | NULL | **nunca editado por humano**; preenchido só pela homologação (contato nativo) |
| homologado_em | timestamptz | NULL | NULL | momento do vínculo do Telegram |
| email_colaborador | varchar(100) | NOT NULL | — | formato validado (RN02) |
| funcao | enum `funcao_colaborador` | NOT NULL | — | define o perfil: MASTER, GESTOR, COZINHA, VENDEDOR, AJUDANTE, ENTREGADOR |
| auth_user_id | uuid | UNIQUE, NULL, FK `auth.users` | NULL | **[T]** conta do painel (só perfis com canal web) |
| data_inicio_contrato | date | NOT NULL | — | |
| jornada_semanal | numeric(5,2) | NOT NULL | — | horas/semana |
| custo_hora | numeric(12,2) | NOT NULL | 0.00 | |
| salario_base | numeric(12,2) | NOT NULL | 0.00 | |
| status_colaborador | enum `status_colaborador` | NOT NULL | 'ATIVO' | ATIVO, INATIVO, SUSPENSO. INATIVO bloqueia o bot na hora |

Invariantes: no máximo **um** registro com `funcao = 'MASTER'` (índice único parcial). Ninguém cria MASTER pelo painel ([D35](../decisoes-de-consolidacao.md)).

---

## Contexto `customers` — Clientes e captação

### 2. `clientes`

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| cliente_id | bigint | PK identity | — | |
| nome_cliente | varchar(150) | NULL até a coleta | — | razão social ou nome completo |
| nome_fantasia | varchar(150) | NULL | — | PJ ([D33](../decisoes-de-consolidacao.md)) |
| cpf_cnpj | varchar(14) | UNIQUE, NULL | — | 11 ou 14 dígitos com algoritmo (RN01). Opcional no lead |
| inscricao_estadual | varchar(20) | NULL | — | PJ |
| email_cliente | varchar(100) | NULL até a coleta | — | RN02 |
| responsavel_cliente | varchar(100) | NULL | — | pessoa de contato |
| telefone_cliente | varchar(15) | NOT NULL, UNIQUE | — | **chave mestra do cadastro**; dígitos com DDI 55 |
| telegram_chat_id | bigint | UNIQUE, NULL | — | vinculado na T02/T03/T06 |
| data_nascimento | date | NULL | — | |
| cep, logradouro, numero, complemento, bairro, cidade, uf | varchar | NULL até a coleta | — | endereço estruturado ([D32](../decisoes-de-consolidacao.md)) |
| latitude_cliente | numeric(10,8) | NULL | — | RN19; obrigatória para virar `cliente_ativo` |
| longitude_cliente | numeric(11,8) | NULL | — | RN19 |
| origem_coordenada | enum `origem_coordenada` | NULL | — | GEOCODER, PIN_TELEGRAM, MANUAL_PAINEL ([ADR 0004](../adr/0004-geocodificacao.md)) |
| dias_entrega | varchar(50) | NULL | — | "seg,qua,sex" (checkboxes) |
| horario_preferencial | varchar(50) | NULL | — | |
| observacoes | text | NULL | — | |
| perfil_comercial | enum `perfil_comercial` | NOT NULL | 'PRE_PAGO' | PRE_PAGO, FATURADO_QUINZENAL, FATURADO_MENSAL. Só Gestor/Master muda ([D11](../decisoes-de-consolidacao.md)) |
| estado_cadastro | enum `estado_cadastro` | NOT NULL | — | máquina T01–T11 ([maquinas-de-estado.md](maquinas-de-estado.md)) |
| status_cliente | enum `status_cliente` | NOT NULL | 'ATIVO' | ATIVO, INATIVO, BLOQUEADO (operacional, [D28](../decisoes-de-consolidacao.md)) |
| tentativas_falhas | int | NOT NULL | 0 | alimenta a T10 (≥ 5) |
| expira_em | timestamptz | NULL | — | `lead_web_parcial`: criação + 24h |
| motivo_cancelamento, data_cancelamento | text, timestamptz | NULL | — | T07 |
| motivo_bloqueio, data_bloqueio | text, timestamptz | NULL | — | T10 |
| data_cadastro_completo | timestamptz | NULL | — | T05 (métrica de tempo de cadastro) |
| ultimo_acesso_telegram | timestamptz | NULL | — | T06 |
| anonimizado_em | timestamptz | NULL | — | limpeza 30 dias após `cancelado`/`expirado` ([D30](../decisoes-de-consolidacao.md)) |

Regra: se o telefone for alterado no painel, o `telegram_chat_id` é **zerado** e o cliente precisa se reautenticar no bot.

---

## Contexto `inventory` — Fornecedores, lotes e baixas

### 3. `fornecedores`

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| fornecedor_id | bigint | PK identity | — | |
| nome_fornecedor | varchar(150) | NOT NULL | — | |
| cpf_cnpj | varchar(14) | NOT NULL, UNIQUE | — | RN01 |
| email_fornecedor | varchar(100) | NOT NULL | — | RN02 |
| responsavel_fornecedor | varchar(100) | NULL | — | |
| cep, logradouro, numero, complemento, bairro, cidade, uf | varchar | NOT NULL (exceto complemento) | — | |
| telefone_fornecedor | varchar(15) | NOT NULL | — | RN02 |
| latitude_fornecedor / longitude_fornecedor | numeric | NULL | — | RN19 |
| observacoes | text | NULL | — | |
| status_fornecedor | enum `status_fornecedor` | NOT NULL | 'ATIVO' | ATIVO, INATIVO, PREFERENCIAL |
| prazo_pagamento_dias | int | NOT NULL | 30 | vencimento padrão da conta a pagar (RN13; o fluxo de compras usava 30 dias fixos) |

### 4. `horario_fornecedores`

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| horario_id | bigint | PK identity | — | |
| fornecedor_id | bigint | FK, NOT NULL | — | |
| dia_funcionamento | enum `dia_semana` | NOT NULL; UNIQUE (fornecedor_id, dia) | — | seg…dom |
| status_dia_funcionamento | enum | NOT NULL | — | ABERTO, FECHADO |
| hora_abertura, hora_inicio_intervalo, hora_fim_intervalo, hora_fechamento | time | NULL se FECHADO | — | HH:MM |
| ultima_atualizacao | timestamptz | NOT NULL | now() | RN03, preenchido pelo sistema |
| quem_atualizou | bigint | FK colaboradores, NOT NULL | — | RN03, preenchido com o usuário da sessão |

### 8. `baixas_estoque`
Saídas que não são venda: descarte, quebra, vencimento, consumo interno (RN06).

| Coluna | Tipo | Restrições | Regra |
|---|---|---|---|
| id | bigint | PK identity | |
| produto_id | bigint | FK, NOT NULL | |
| quantidade | numeric(12,3) | NOT NULL, > 0 | |
| tipo_motivo | enum `motivo_baixa` | NOT NULL | VENCIMENTO, DESCARTE_PROCESSO, QUEBRA_ESTRAGOU, CONSUMO_INTERNO |
| lote_id | bigint | FK entradas_estoque, NULL | lote indicado em VENCIMENTO; nos outros motivos o sistema consome por PEPS ([D25](../decisoes-de-consolidacao.md)) |
| observacao | text | NULL | ex.: "perda por limpeza de hortaliças" |
| usuario_id | bigint | FK colaboradores, NOT NULL | quem lançou |
| data_registro | timestamptz | NOT NULL default now() | |

### 10. `entradas_estoque` (lotes PEPS)

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| id | bigint | PK identity | — | ID do lote |
| produto_id | bigint | FK, NOT NULL | — | só `tipo_produto = 'COMPRADO'` |
| fornecedor_id | bigint | FK, NULL | — | |
| numero_nf | varchar(44) | NULL | — | [D24](../decisoes-de-consolidacao.md) |
| valor_total_compra | numeric(12,2) | NOT NULL | — | |
| quantidade_adquirida | numeric(12,3) | NOT NULL, > 0 | — | |
| custo_unitario | numeric(14,6) | NOT NULL | — | = valor_total ÷ quantidade, **congelado e imutável** (RN05) |
| marca | varchar(50) | NULL | — | |
| data_compra | date | NOT NULL | — | ordena o PEPS (desempate: `id`) |
| data_validade | date | NULL | — | lote vencido sai da fila do PEPS |
| quantidade_em_estoque | numeric(12,3) | NOT NULL, ≥ 0 | = quantidade_adquirida | só diminui |
| status_lote | enum `status_lote` | NOT NULL | 'disponivel' | disponivel, esgotado, retido_vencido |
| data_atualizacao_estoque | timestamptz | NOT NULL | now() | |
| veiculo_id | bigint | FK frota_veiculos, NULL | — | veículo usado na compra |
| registrado_por | bigint | FK colaboradores, NOT NULL | — | |

Índice para PEPS: `(produto_id, data_compra, id) WHERE status_lote = 'disponivel'`.

---

## Contexto `catalog` — Produtos, ficha técnica e preço

### 5. `produtos`

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| produto_id | bigint | PK identity | — | |
| nome_produto | varchar(100) | NOT NULL | — | |
| descricao | text | NULL | — | exibida no catálogo |
| unidade_medida | enum `unidade_medida` | NOT NULL | — | UND, KG, LITRO, ML, BANDEJA (nunca "colher"/"pitada") |
| marca | varchar(50) | NULL | — | |
| fornecedor_id | bigint | FK, NULL | — | só COMPRADO |
| tipo_produto | enum `tipo_produto` | NOT NULL | 'COMPRADO' | COMPRADO, MANUFATURADO ([D22](../decisoes-de-consolidacao.md)) |
| vendavel | boolean | NOT NULL | false | true → aparece no catálogo do bot. MANUFATURADO é sempre vendável |
| controla_estoque | boolean | NOT NULL | true | false = insumo "virtual"/rateio (Opção B da doc: entra no custo, sem baixa) |
| ativo | boolean | NOT NULL | true | exclusão lógica |

### 7. `composicao_manufaturados` (ficha técnica)

| Coluna | Tipo | Restrições | Regra |
|---|---|---|---|
| composicao_manufaturados_id | bigint | PK identity | |
| produto_pai_id | bigint | FK, NOT NULL | precisa ser MANUFATURADO (validado no domínio e por trigger) |
| insumo_filho_id | bigint | FK, NOT NULL; UNIQUE (pai, filho) | precisa ser COMPRADO |
| quantidade_necessaria | numeric(12,6) | NOT NULL, > 0 | por **1 unidade** do pai. A tela aceita "por lote de N" e divide (Opção A da doc) |

### 9. `precificacao_e_estoque` (1:1 com produtos)

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| produto_id | bigint | PK e FK | — | |
| origem | enum `tipo_produto` | NOT NULL | — | espelha `tipo_produto` |
| custo_unitario | numeric(14,6) | NOT NULL | 0 | COMPRADO: custo do último lote (RN05). MANUFATURADO: soma da ficha (RN04), **nunca digitado** |
| custo_operacional | numeric(12,2) | NOT NULL | 0 | rateio por unidade (embalagem, gás, energia) |
| percentual_lucro | numeric(5,2) | NOT NULL | 0 | |
| preco_venda | numeric(12,2) | NOT NULL | 0 | **fonte única do preço** ([D20](../decisoes-de-consolidacao.md)); sugerido = (custo + operacional) × (1 + lucro%), editável pelo Master |
| estoque_minimo | numeric(12,3) | NOT NULL | 0 | RN08 |
| estoque_atual | numeric(12,3) | NOT NULL | 0 | só o sistema altera (entradas, baixas, produção, RN10) |
| alerta_estoque | boolean | GENERATED (estoque_atual ≤ estoque_minimo) | — | RN08 |
| data_registro | timestamptz | NOT NULL | now() | última modificação |

---

## Contexto `production` — Ordens de produção

### 11. `registro_producao`

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| id | bigint | PK identity | — | número da OP |
| produto_id | bigint | FK, NOT NULL | — | MANUFATURADO |
| pedido_id | bigint | FK, NULL | — | preenchido na OP automática da RN10 ([D10](../decisoes-de-consolidacao.md)) |
| quantidade_produzida | numeric(12,3) | NOT NULL, > 0 | — | |
| custo_producao_total | numeric(12,2) | NOT NULL | 0 | soma dos insumos consumidos + custo operacional |
| custo_unitario_producao | numeric(14,6) | NOT NULL | 0 | total ÷ quantidade |
| status_producao | enum `status_producao` | NOT NULL | 'pendente' | pendente, concluida, cancelada |
| colaborador_id | bigint | FK, NULL | — | responsável (Cozinha/Gestor) |
| data_producao | timestamptz | NOT NULL | now() | |
| concluida_em | timestamptz | NULL | — | |

### 12. `insumos_consumidos_producao` (append-only)

| Coluna | Tipo | Restrições | Regra |
|---|---|---|---|
| id | bigint | PK identity | |
| producao_id | bigint | FK registro_producao, NOT NULL | |
| lote_id | bigint | FK entradas_estoque, NOT NULL | a doc chama de `historico_compras_id`: de qual lote saiu |
| quantidade_consumida | numeric(12,3) | NOT NULL, > 0 | |
| custo_insumo_na_data | numeric(14,6) | NOT NULL | custo do lote, congelado |

---

## Contexto `orders` — Pedidos

### 13. `pedidos`

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| id | bigint | PK identity | — | número do pedido |
| data_pedido | timestamptz | NOT NULL | now() | |
| cliente_id | bigint | FK, NOT NULL | — | |
| colaborador_id | bigint | FK, NULL | — | quem registrou (NULL quando o próprio cliente faz pelo bot) |
| canal_origem | enum `canal` | NOT NULL | — | BOT_TELEGRAM, PAINEL_WEB ([D19](../decisoes-de-consolidacao.md)) |
| tipo_pedido | enum `tipo_pedido` | NOT NULL | 'ENTREGA' | ENTREGA, RETIRADA_BALCAO |
| endereco_entrega | text | NOT NULL | — | copiado do cliente, editável |
| latitude_entrega / longitude_entrega | numeric | NULL | — | cópia estática (RN19) |
| distancia_km | numeric(8,3) | NULL | — | Haversine sede → entrega (RN20) |
| taxa_entrega | numeric(12,2) | NOT NULL | 0 | RN20; zero em RETIRADA_BALCAO |
| subtotal_itens | numeric(12,2) | NOT NULL | 0 | Σ itens (RN09) |
| valor_total | numeric(12,2) | NOT NULL | 0 | **calculado**: subtotal + taxa (RN09) |
| forma_pagamento | enum `forma_pagamento` | NOT NULL | — | PIX, DINHEIRO, CREDITO, DEBITO, FATURADO ([D12](../decisoes-de-consolidacao.md)) |
| data_entrega_prevista | date | NOT NULL | — | |
| observacoes | text | NULL | — | |
| status_pedido | enum `status_pedido` | NOT NULL | 'pedido_em_criacao' | máquina P01–P08 ([D07](../decisoes-de-consolidacao.md)) |
| status_alterado_em | timestamptz | NOT NULL | now() | base do `tempo_no_status_minutos` |
| motivo_cancelamento | text | NULL | — | P08 |

Proibido `DELETE` depois de existir recebimento (sempre existe a partir de P02) — RN11.1.

### 14. `itens_pedido`

| Coluna | Tipo | Restrições | Regra |
|---|---|---|---|
| id | bigint | PK identity | |
| pedido_id | bigint | FK, NOT NULL | |
| produto_id | bigint | FK, NOT NULL | produto vendável |
| quantidade | numeric(12,3) | NOT NULL, > 0 | |
| preco_unitario_venda | numeric(12,2) | NOT NULL | **congelado** de `precificacao_e_estoque.preco_venda` no momento da inclusão (RN09) |
| subtotal | numeric(12,2) | NOT NULL | quantidade × preço |

Itens só mudam enquanto o pedido está em `pedido_em_criacao` ou `pedido_pendente`. A partir de `em_producao`, nenhum item é removido.

---

## Contexto `delivery` — Entregas

### 15. `controle_entrega`

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| controle_entregas_id | bigint | PK identity | — | |
| pedido_id | bigint | FK, NOT NULL | — | um pedido pode ter mais de uma tentativa (redespacho após `retido_logistica`); **só uma ativa** (índice único parcial) |
| entregador_id | bigint | FK colaboradores, NULL | — | preenchido no aceite (primeiro aceite trava) ou na atribuição |
| veiculo_id | bigint | FK, NULL | — | escolhido no aceite |
| status_entrega | enum `status_entrega` | NOT NULL | 'em_processamento' | [D16](../decisoes-de-consolidacao.md) |
| codigo_entrega | char(4) | NULL | — | **CSP** `[A-Z][0-9]{3}`, gerado ao despachar (RN11.2) |
| tentativas_csp | int | NOT NULL | 0 | erros de digitação do CSP (alerta a partir de 3) |
| tempo_estimado_min | int | NULL | — | enviado ao cliente (RN11.2) |
| recebedor_nome | varchar(100) | NULL | — | |
| data_hora_despacho | timestamptz | NULL | — | |
| data_hora_entrega | timestamptz | NULL | — | |
| motivo_estorno | enum `motivo_estorno` | NULL | — | NAO_LOCALIZADO, NINGUEM_ATENDEU, SEM_CSP, RECUSADO, DEVOLVIDO |
| observacoes_pedido | text | NULL | — | vindas do pedido |
| observacoes_entrega | text | NULL | — | ocorrências |
| data_registro | timestamptz | NOT NULL | now() | |

Depois de `entregue` ou `estornada`, a linha fica **imutável**.

---

## Contexto `finance` — Financeiro

### 16. `financeiro_recebimentos`

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| id | bigint | PK identity | — | |
| pedido_id | bigint | FK, NOT NULL, UNIQUE | — | aberto automaticamente na P02 (RN12) |
| valor_cobrado | numeric(12,2) | NOT NULL | — | = valor_total do pedido |
| forma_pagamento | enum `forma_pagamento` | NOT NULL | — | |
| status_recebimento | enum `status_recebimento` | NOT NULL | 'PENDENTE' | [D14](../decisoes-de-consolidacao.md) |
| data_vencimento | date | NOT NULL | — | pedido do dia → data do pedido; FATURADO → fechamento do período |
| data_pagamento | timestamptz | NULL | — | |
| codigo_transacao_gateway | varchar(100) | NULL, UNIQUE | — | Mercado Pago (RN21) |
| pix_copia_e_cola | text | NULL | — | BR Code (RN22.2 estático / RN22 dinâmico) |
| pix_qr_code_url | text | NULL | — | caminho no Storage |
| comprovante_url | text | NULL | — | caminho no bucket privado `comprovantes` (RN23) |
| conferido_por | bigint | FK colaboradores, NULL | — | quem aprovou o comprovante |

### 17. `financeiro_pagamentos`

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| id | bigint | PK identity | — | |
| categoria_despesa | enum `categoria_despesa` | NOT NULL | — | COMPRA_INSUMOS, SALARIO_COLABORADOR, PRO_LABORE, ALUGUEL, ENERGIA, AGUA, INTERNET_TELEFONE, COMBUSTIVEL, MANUTENCAO_VEICULO, SEGURO_VEICULO, IPVA_LICENCIAMENTO, REEMBOLSO_KM, IMPOSTOS, OUTROS |
| descricao | varchar(250) | NOT NULL | — | |
| valor_despesa | numeric(12,2) | NOT NULL, > 0 | — | |
| data_vencimento | date | NOT NULL | — | |
| status_pagamento | enum `status_pagamento` | NOT NULL | 'A_PAGAR' | A_PAGAR, PAGO, ATRASADO, CANCELADO |
| data_pagamento | timestamptz | NULL | — | |
| colaborador_id | bigint | FK, NULL | — | SALARIO_COLABORADOR |
| entradas_estoque_id | bigint | FK, NULL, UNIQUE | — | COMPRA_INSUMOS (RN13) |
| fornecedor_id | bigint | FK, NULL | — | |
| frota_gasto_id | bigint | FK, NULL, UNIQUE | — | gastos de frota (RN15) |

### 18. `financeiro_extrato_fluxo` (livro-caixa, append-only)

| Coluna | Tipo | Restrições | Regra |
|---|---|---|---|
| id | bigint | PK identity | |
| tipo_movimento | enum | NOT NULL | RECEITA, DESPESA |
| origem_tabela | enum | NOT NULL | RECEBIMENTOS, PAGAMENTOS, ESTORNO_RECEBIMENTO ([D15](../decisoes-de-consolidacao.md)) |
| origem_id | bigint | NOT NULL | id do recebimento/pagamento |
| valor | numeric(12,2) | NOT NULL, > 0 | sempre positivo; o sinal vem do tipo |
| data_competencia | date | NOT NULL | fato gerador |
| data_caixa | timestamptz | NOT NULL | dinheiro de fato (regime de caixa) |

UNIQUE `(origem_tabela, origem_id)`: um evento não entra duas vezes no caixa (idempotência do webhook RN21).

---

## Contexto `fleet` — Frota e hodômetro

### 19. `frota_veiculos`

| Coluna | Tipo | Restrições | Padrão | Regra |
|---|---|---|---|---|
| id | bigint | PK identity | — | |
| placa | varchar(7) | NOT NULL, UNIQUE | — | maiúsculas, sem hífen; Mercosul `AAA0A00` ou antiga `AAA0000` |
| marca, modelo | varchar(50) | NOT NULL | — | |
| ano_fabricacao | smallint | NULL | — | |
| tipo_veiculo | enum | NOT NULL | 'MOTO' | MOTO, CARRO, UTILITARIO |
| tipo_propriedade | enum | NOT NULL | 'PROPRIO' | PROPRIO, TERCEIRIZADO, ALUGADO, COLABORADOR |
| odometro_inicial | numeric(10,1) | NOT NULL | — | km |
| odometro_atual | numeric(10,1) | NOT NULL | — | atualizado por gastos (odômetro informado) e viagens do hodômetro |
| entregador_responsavel_id | bigint | FK colaboradores, NULL | — | precisa ser ENTREGADOR ATIVO |
| status_veiculo | enum `status_veiculo` | NOT NULL | 'ativo_disponivel' | [D36](../decisoes-de-consolidacao.md) |

### 20. `frota_gastos`

| Coluna | Tipo | Restrições | Regra |
|---|---|---|---|
| id | bigint | PK identity | |
| veiculo_id | bigint | FK, NOT NULL | |
| tipo_gasto | enum `tipo_gasto_frota` | NOT NULL | COMBUSTIVEL, MANUTENCAO_PREVENTIVA, MANUTENCAO_CORRETIVA, SEGURO, IPVA_LICENCIAMENTO, REEMBOLSO_KM |
| valor_gasto | numeric(12,2) | NOT NULL, > 0 | |
| litros | numeric(8,3) | NULL | combustível (km/L) |
| odometro_registro | numeric(10,1) | NULL | km no momento do gasto |
| data_gasto | date | NOT NULL | |
| status_pagamento_informado | enum `status_pagamento` | NOT NULL | herdado pela conta a pagar (RN15) |
| registrado_por | bigint | FK colaboradores, NOT NULL | |

### 20a. `frota_viagens` (hodômetro — [ADR 0005](../adr/0005-mini-app-hodometro.md))

| Coluna | Tipo | Restrições | Regra |
|---|---|---|---|
| id | bigint | PK identity | (era `ID_Viagem` "VIG-…") |
| veiculo_id | bigint | FK, NOT NULL | |
| entregador_id | bigint | FK colaboradores, NOT NULL | |
| controle_entrega_id | bigint | FK, NULL | viagem ligada a uma entrega (opcional) |
| hodometro_inicial | numeric(10,1) | NOT NULL | km digitado/confirmado no início |
| hodometro_final | numeric(10,1) | NULL | inicial + distância GPS |
| distancia_gps_km | numeric(10,3) | NULL | Haversine dos pontos válidos |
| iniciada_em / finalizada_em | timestamptz | — | |
| lat/long inicial e final | numeric | NULL | |
| status_viagem | enum | NOT NULL | em_andamento, finalizada, descartada |

### 20b. `frota_rastreio` (append-only; era a aba `Tracker`)

| Coluna | Tipo | Regra |
|---|---|---|
| id | bigint PK | |
| viagem_id | bigint FK | |
| capturado_em | timestamptz | hora do celular, **validada** pelo servidor (não pode ser futura nem anterior ao início da viagem) |
| recebido_em | timestamptz default now() | hora do servidor |
| latitude / longitude | numeric | |
| precisao_m | numeric(6,1) | pontos com precisão > `gps_precisao_max_m` são descartados |

Índice `(viagem_id, capturado_em)`. Retenção de pontos brutos: 90 dias (LGPD — minimização); depois fica só o resumo da viagem.

### 20c. `frota_posicao_atual` (1 linha por veículo; era `EstadoAtual`)

| Coluna | Tipo | Regra |
|---|---|---|
| veiculo_id | bigint PK/FK | |
| atualizado_em | timestamptz | ativo < 5 min · sem sinal > 10 min |
| latitude / longitude / precisao_m | numeric | |
| viagem_id | bigint FK NULL | |

---

## Contexto `settings`

### 21. `configuracoes_sistema` (uma linha só: `id = 1`, CHECK)

| Coluna | Tipo | Padrão | Uso |
|---|---|---|---|
| id | smallint PK CHECK (id = 1) | 1 | |
| razao_social, nome_fantasia | varchar(100) | — | |
| cnpj_empresa | varchar(14) | — | RN01 |
| telefone_oficial | varchar(15) | — | |
| chave_pix_sede | varchar(100) | — | RN22.2 |
| cidade_pix | varchar(15) | — | exigido pelo BR Code |
| endereco_sede (estruturado) | varchar | — | |
| latitude_sede / longitude_sede | numeric | — | RN19 |
| frete_km_isento | numeric(5,2) | 5.00 | RN20 |
| frete_taxa_base | numeric(12,2) | 5.00 | RN20 |
| frete_valor_km_excedente | numeric(12,2) | 1.00 | RN20 |
| raio_entrega_max_km | numeric(5,2) | — | pedido acima é recusado |
| tempo_medio_preparo_min | int | — | tempo estimado (RN11.2) |
| velocidade_media_kmh | numeric(5,1) | 25.0 | **[T]** tempo estimado ([ADR 0004](../adr/0004-geocodificacao.md)) |
| fator_rota | numeric(4,2) | 1.30 | **[T]** linha reta → rua |
| custo_terceirizacao_teto | numeric(12,2) | 0.00 | RN16 |
| horario_abertura / horario_fechamento | time | — | bot recusa pedido fora do horário |
| status_operacao | enum | 'OPERANDO' | OPERANDO, EM_MANUTENCAO (bot trava pedidos e cadastros) |
| mensagem_manutencao | text | — | |
| gps_precisao_max_m | numeric(5,1) | 20.0 | hodômetro (`ACCURACY_MAX`) |
| gps_dist_min_m | numeric(5,1) | 15.0 | hodômetro (`DIST_MIN_METROS`) |
| gps_intervalo_s | int | 30 | hodômetro |

Sem token do bot aqui ([D40](../decisoes-de-consolidacao.md)).

---

## Bot e auditoria

### `sessoes_bot` (estado da conversa — Mapa v1.2)

| Coluna | Tipo | Regra |
|---|---|---|
| telegram_chat_id | bigint PK | |
| cliente_id | bigint FK NULL | |
| colaborador_id | bigint FK NULL | |
| perfil | enum `perfil` | perfil resolvido na sessão |
| estado_atual | varchar(40) | estado da FSM ([fluxos/bot-telegram.md](../fluxos/bot-telegram.md)) |
| subestado | varchar(40) NULL | ex.: campo sendo coletado |
| pedido_id_ativo | bigint FK NULL | |
| payload_temp | jsonb default '{}' | carrinho e dados parciais; limpo após confirmar |
| ultimo_update_id | bigint | **[T]** idempotência: update repetido do Telegram é ignorado |
| mensagem_painel_id | bigint NULL | **[T]** mensagem que o bot edita (`editMessageText`) |
| ultimo_acesso | timestamptz | TTL: pré-cadastro 30 min |

### `notificacoes_pendentes` (outbox — [T])
`id`, `criado_em`, `destino_chat_id bigint`, `tipo` (CSP_CLIENTE, NOVA_ENTREGA, ESTORNO_ALERTA, NOVO_CLIENTE, LEAD_EXPIRADO, ESTOQUE_BAIXO, ...), `payload jsonb`, `enviado_em NULL`, `tentativas int`, `erro text NULL`. Os casos de uso gravam a notificação **na mesma transação** da mudança de estado; um worker envia ao Telegram e marca `enviado_em`. Se o Telegram cair, nada se perde.

### 22. `log_estoque_manufaturados` (append-only)
`id_log`, `data_hora`, `produto_id`, `quantidade_movimentada numeric(12,3)` (+ entrada / − saída), `tipo_movimentacao` (VENDA, PRODUCAO, PERDA, BALANCO), `quem_executou` (FK colaboradores, NULL para sistema), `origem_id` (pedido/OP/baixa).

### 23. `log_pedidos` (append-only)
`id_log`, `data_hora`, `pedido_id`, `status_anterior`, `status_novo`, `tempo_no_status_minutos int` (calculado no INSERT), `executor_id` NULL, `canal_origem`.

### 24. `log_entregas` (append-only)
`id_log`, `data_hora`, `entrega_id`, `entregador_id`, `status_entrega`, `distancia_km numeric(8,3)` **estática**, `latitude_entrega`, `longitude_entrega` (cópia, RN19), `motivo_estorno` NULL.

### 25. `log_clientes` (append-only)
`id_log`, `data_hora`, `cliente_id`, `acao_executada` (NOVO_CADASTRO_TELEGRAM, NOVO_LEAD_WEB, ALTEROU_ENDERECO, ALTEROU_TELEFONE, BLOQUEADO, DESBLOQUEADO, ANONIMIZADO), `canal_origem` (BOT_TELEGRAM, PAINEL_WEB, SISTEMA).

### 26. `historico_estados` (append-only — RN-HE01…RN-HE12)

| Coluna | Tipo | Regra |
|---|---|---|
| historico_id | bigint PK identity | |
| maquina | enum | CADASTRO, PEDIDO (RN-HE04) |
| entidade_id | bigint | cliente_id ou pedido_id |
| telegram_chat_id | bigint NULL | |
| estado_anterior | varchar(40) NULL | NULL nas criações (T01, T03, P01) |
| estado_novo | varchar(40) NOT NULL | validado contra a máquina (RN-HE05); igual ao anterior só na T04 (RN-HE06) |
| evento_disparador | varchar(60) NOT NULL | nome canônico do evento |
| transicao_id | varchar(5) | T01–T11, P01–P08 (+ P05b) |
| canal_origem | enum | BOT_TELEGRAM, PAINEL_WEB, SISTEMA |
| executor_id | bigint NULL | obrigatório na T11 (RN-HE07). A doc usava `0`; aqui é NULL |
| dados_contexto | jsonb default '{}' | ≤ 2.000 caracteres |
| percentual_cadastro | smallint 0–100 | só CADASTRO |
| duracao_estado_minutos | int ≥ 0 | calculado no INSERT (RN-HE08) |
| sucesso | boolean NOT NULL default true | |
| motivo_falha | varchar(100) NULL | obrigatório se `sucesso = false` |
| data_hora_evento | timestamptz NOT NULL default now() | **sempre do servidor** (RN-HE02) |

### 27. `log_sistema` (append-only — [D41](../decisoes-de-consolidacao.md))
`id_log`, `data_hora`, `usuario_id` (FK colaboradores, NULL = sistema), `perfil_usuario`, `acao` (CADASTRO_VEICULO, ALTERACAO_CONFIGURACOES_GLOBAIS, ALTERACAO_PERMISSOES, TENTATIVA_ACESSO_NEGADO, ...), `detalhes jsonb`, `ip inet NULL`. Toda ação do Master gera uma linha.

---

## Enums

| Enum | Valores |
|---|---|
| funcao_colaborador / perfil | MASTER, GESTOR, COZINHA, VENDEDOR, AJUDANTE, ENTREGADOR (+ CLIENTE_CADASTRADO, CLIENTE_PRE_CADASTRADO, LEAD em `perfil`) |
| status_colaborador | ATIVO, INATIVO, SUSPENSO |
| estado_cadastro | lead_web_parcial, lead_telegram_parcial, cliente_ativo, cancelado, bloqueado_seguranca, expirado |
| status_cliente | ATIVO, INATIVO, BLOQUEADO |
| perfil_comercial | PRE_PAGO, FATURADO_QUINZENAL, FATURADO_MENSAL |
| status_fornecedor | ATIVO, INATIVO, PREFERENCIAL |
| tipo_produto | COMPRADO, MANUFATURADO |
| unidade_medida | UND, KG, LITRO, ML, BANDEJA |
| motivo_baixa | VENCIMENTO, DESCARTE_PROCESSO, QUEBRA_ESTRAGOU, CONSUMO_INTERNO |
| status_lote | disponivel, esgotado, retido_vencido |
| status_producao | pendente, concluida, cancelada |
| status_pedido | pedido_em_criacao, pedido_pendente, pedido_aguardando_pagamento, pedido_pago, pedido_em_producao, pedido_pronto_para_entrega, pedido_saiu_para_entrega, pedido_retido_logistica, pedido_concluido, pedido_cancelado |
| tipo_pedido | ENTREGA, RETIRADA_BALCAO |
| forma_pagamento | PIX, DINHEIRO, CREDITO, DEBITO, FATURADO |
| status_recebimento | PENDENTE, AGUARDANDO_CONFERENCIA, PAGO, ATRASADO, CANCELADO, ESTORNADO |
| status_pagamento | A_PAGAR, PAGO, ATRASADO, CANCELADO |
| status_entrega | em_processamento, aguardando_aceite, aceita, em_deslocamento, entregue, estornada, cancelada |
| motivo_estorno | NAO_LOCALIZADO, NINGUEM_ATENDEU, SEM_CSP, RECUSADO, DEVOLVIDO |
| status_veiculo | ativo_disponivel, em_rota, manutencao, baixado |
| canal | BOT_TELEGRAM, PAINEL_WEB, SISTEMA |
| dia_semana | seg, ter, qua, qui, sex, sab, dom |
| origem_coordenada | GEOCODER, PIN_TELEGRAM, MANUAL_PAINEL |

## Jobs agendados (pg_cron)

| Job | Frequência | O que faz |
|---|---|---|
| expirar_leads_web | a cada 1h | T08: `lead_web_parcial` com `expira_em < now()` → `expirado` |
| expirar_sessoes_pre_cadastro | a cada 10 min | sessão de pré-cadastro inativa há mais de 30 min é encerrada |
| marcar_atrasados | diário 00:05 | recebimentos/pagamentos vencidos → `ATRASADO` |
| reter_lotes_vencidos | diário 00:10 | lote com `data_validade < hoje` → `retido_vencido` + alerta |
| anonimizar_cadastros | diário 03:00 | `cancelado`/`expirado` há mais de 30 dias → anonimiza (D30) |
| limpar_rastreio | semanal | apaga pontos de `frota_rastreio` com mais de 90 dias |

Jobs que precisam **mandar mensagem no Telegram** (ex.: avisar o gestor) gravam um evento numa fila (`notificacoes_pendentes`) que a API consome; o banco não fala com o Telegram.
