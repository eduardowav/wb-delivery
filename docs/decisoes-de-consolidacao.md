# Decisões de consolidação — de Sheets/Apps Script para Postgres/Python

A documentação original (v1.1 + Mapa v1.2) foi escrita em camadas, ao longo de várias conversas, e tem **contradições internas**. Para "não alterar o esquema", cada contradição foi resolvida escolhendo uma das versões **que já existiam**. Só se acrescentou algo quando a troca de tecnologia exigiu ou quando a própria doc referenciava um campo que nunca foi definido.

Legenda da origem: **[E]** escolhida pelo Eduardo no kickoff · **[K]** decidida no kickoff com base na doc (revisável) · **[T]** exigida pela troca de tecnologia.

> Hierarquia de fontes quando algo não estiver aqui: (1) este documento → (2) Mapa v1.2 → (3) regras RN da v1.1 → (4) tabelas da v1.1 → (5) mockups e esboços de código da v1.1.

## Perfis, canais e permissões

| # | Conflito | Decisão | Origem |
|---|---|---|---|
| D01 | Três tabelas diferentes de "perfil × canal" | Tabela do **Mapa v1.2**: Master web+bot · Gestor web+bot · Cozinha web · Vendedor bot · Ajudante nenhum · Entregador bot · Cliente cadastrado bot · Cliente pré-cadastrado bot · Lead formulário web | [E] |
| D02 | Seção "2-Gestor" (restrito) × matriz do Mapa (quase total) × Configurações (403) | **Matriz do Mapa v1.2.** O Gestor não faz financeiro, só lê configurações, não faz exclusão física e não cria Master/Gestor | [E] |
| D03 | Perfil FINANCEIRO aparece na matriz "FIN" e no Mapa, mas não na lista dos 8 perfis | **Não existe.** Onde a doc diz FINANCEIRO, leia MASTER. Perfil dedicado vai para o [pós-MVP](pos-mvp.md) | [E] |
| D04 | Homologação do colaborador: "contato nativo" × "4 primeiros dígitos do CPF" | **Só contato nativo**: `contact.user_id == message.from.id`, telefone normalizado igual ao cadastrado, colaborador `ATIVO` | [E] |
| D05 | Cancelar pedido avançado exige credencial "Gerente" (RN11) × "Master" (Cozinha, Mapa) | **Master.** Os demais perfis autorizados cancelam só até `em_producao` | [K] |
| D06 | Painel autenticado por "chat_id do Master" (bootstrap) × login e senha (menus web) | **Supabase Auth (e-mail+senha) + "Entrar com Telegram" opcional**. O `telegram_chat_id` continua sendo a identidade no bot | [E][T] |

## Pedido, pagamento e entrega

| # | Conflito | Decisão | Origem |
|---|---|---|---|
| D07 | Quatro listas de status do pedido (tabela, máquina P01–P08, painel KDS, fluxo de entrega) | **Máquina P01–P08 + `pronto_para_entrega` + `retido_logistica`.** Ver a equivalência abaixo e [maquinas-de-estado.md](dominio/maquinas-de-estado.md) | [E] |
| D08 | CSP: "letra+3 dígitos ao despachar" × 6 dígitos × "CSP-9584-XYZ" na confirmação | **RN11.2: uma letra + 3 dígitos (A123), gerado ao despachar** e enviado ao cliente com o tempo estimado | [E] |
| D09 | Baixa de estoque do pedido: "ao entrar em `em_producao`" (RN10) × "ao concluir preparo" (KDS) | **RN10, na transição para `em_producao`**, numa transação só | [E] |
| D10 | OP (RN07) soma o manufaturado ao estoque, mas a RN10 diz que a venda não mexe no estoque do manufaturado | **Sob encomenda + estoque pronto:** a RN10 consome primeiro o manufaturado pronto (de OP antecipada); o que faltar vira **OP automática vinculada ao pedido**, que baixa insumos por PEPS e grava `insumos_consumidos_producao` | [E] |
| D11 | Pagamento faturado/fiado (B2B) não aparece na trava RN10 | **Libera a produção se o cliente tiver perfil comercial faturado aprovado** por Gestor/Master | [E] |
| D12 | Formas de pagamento: PIX, CREDITO, DEBITO, DINHEIRO, FIADO × CARTAO_NA_ENTREGA × "Faturado" | Conjunto único: `PIX`, `DINHEIRO`, `CREDITO`, `DEBITO`, `FATURADO`. Crédito e débito são pagos na entrega (= "cartão na entrega" da RN10); FIADO = FATURADO | [K] |
| D13 | Pagamento na entrega obrigaria passar por `pedido_pago` | Para `DINHEIRO`, `CREDITO`, `DEBITO` e `FATURADO` aprovado, a trava RN10 já está satisfeita: transição **P05b `pendente → em_producao`**. O recebimento fica `PENDENTE` até a entrega (ou o vencimento da fatura) | [K] |
| D14 | Status do recebimento: PENDENTE, PAGO, ATRASADO, CANCELADO × AGUARDANDO_CONFERENCIA (RN23) × ESTORNADO (RN11.1) | União: `PENDENTE`, `AGUARDANDO_CONFERENCIA`, `PAGO`, `ATRASADO`, `CANCELADO`, `ESTORNADO` | [K] |
| D15 | RN11.1 manda "subtrair do saldo" no extrato, mas o extrato é imutável (RN14) | **Contra-lançamento:** o estorno insere uma nova linha `DESPESA` com origem `ESTORNO_RECEBIMENTO`. Nada é editado | [K] |
| D16 | Status da entrega: "Em Processamento/Saiu/Entregue/Tentativa 1" × máquina do bot × log (RETIRADO, EM_ROTA, ENTREGUE, RECUSADO) | Conjunto único: `em_processamento → aguardando_aceite → aceita → em_deslocamento → entregue \| estornada`, mais `cancelada`. O log usa os mesmos valores | [K] |
| D17 | Atribuição do entregador: Gestor atribui (`atribuirEntregador`) × push para todos e o primeiro aceita | **Os dois:** no despacho o operador pode escolher um entregador; se não escolher, todos os entregadores ativos e homologados recebem o card e **o primeiro aceite trava** a corrida (`entregador_id`) | [K] |
| D18 | Depois de `retido_logistica` não havia transição definida | `retido_logistica → saiu_para_entrega` (novo despacho, **novo CSP**) ou `→ cancelado` (Master) | [K] |
| D19 | `taxa_entrega` é usada na RN20 mas não existe na tabela `pedidos` | Acrescentados em `pedidos`: `taxa_entrega`, `distancia_km`, `canal_origem`, `forma_pagamento` (a doc referencia todos) | [K] |
| D20 | Preço de venda em dois lugares (`produtos.preco_venda` e `precificacao_e_estoque.preco_venda`) | **Fonte única: `precificacao_e_estoque.preco_venda`.** `itens_pedido.preco_unitario_venda` congela a partir dela (RN09) | [K] |
| D43 | `RETIRADA_BALCAO` existe como tipo de pedido, mas a máquina só previa a entrega | Transição **P07c `pronto_para_entrega → concluido`** (retirada confirmada no balcão, com pagamento no ato) | [K] |
| D21 | Quem cancela o quê (P08) | Até `em_producao`: perfis com permissão U em pedidos (Gestor, Cozinha, Vendedor) e o próprio cliente (pedidos dele). Depois disso: só Master (D05) | [K] |

## Produtos, estoque e produção

| # | Conflito | Decisão | Origem |
|---|---|---|---|
| D22 | Tipo de produto: COMPRADO/MANUFATURADO × REVENDA/INSUMO/MANUFATURADO | **`COMPRADO` e `MANUFATURADO`** + flag `vendavel`. "Revenda" = `COMPRADO` vendável; "insumo" = `COMPRADO` não vendável (não aparece no catálogo) | [E] |
| D23 | Tabela 6 `controle_estoque` × Mapa v1.2 (26 abas sem ela) | **Não é criada.** Os lotes de compra vivem em `entradas_estoque` (PEPS) e o saldo em `precificacao_e_estoque.estoque_atual` | [K] (segue o Mapa v1.2) |
| D24 | Campos de lote citados no fluxo de compras mas ausentes da tabela (NF, validade, status do lote) | Acrescentados em `entradas_estoque`: `numero_nf`, `data_validade`, `status_lote` (`disponivel`, `esgotado`, `retido_vencido`) | [K] |
| D25 | RN06 (baixa manual) só subtrai `estoque_atual`; os lotes PEPS ficariam dessincronizados | A baixa manual de item `COMPRADO` **consome lotes por PEPS**; em `VENCIMENTO`, consome o lote vencido indicado. O custo unitário não muda (RN06) | [K] |
| D26 | `registro_producao` sem status nem vínculo com pedido | Acrescentados `status_producao` (`pendente`, `concluida`, `cancelada`) e `pedido_id` (opcional, preenchido pela OP automática da D10) | [K] |
| D27 | Custo unitário guardado como DECIMAL(10,2), mas a RN18 proíbe arredondar no meio do cálculo | Custos unitários com `numeric(14,6)`; valores monetários finais com `numeric(12,2)`; quantidades com `numeric(12,3)`. O Python calcula com `Decimal` e arredonda só na exibição | [T] |

## Cadastros

| # | Conflito | Decisão | Origem |
|---|---|---|---|
| D28 | Status do cliente: ATIVO/INATIVO/BLOQUEADO × estados da máquina de cadastro | **Dois campos:** `estado_cadastro` (máquina T01–T11) e `status_cliente` (`ATIVO`, `INATIVO`, `BLOQUEADO`, operacional, depois do cadastro concluído) | [K] |
| D29 | Pré-cadastro concluído sozinho no bot (T05) × Gestor completa no painel (formulário B2B) | **O bot conclui (T05) → `cliente_ativo` pré-pago.** Perfil comercial faturado exige aprovação de Gestor/Master no painel (D11) | [K] |
| D30 | Cancelamento de pré-cadastro: "DELETE físico ou status CANCELADO" | **Status `cancelado`** + anonimização dos dados pessoais após 30 dias (a doc já previa `agendar_limpeza_dados(30_dias)`; também atende à LGPD) | [K] |
| D31 | Telefone: "só DDD+número" (RN02) × "DDI+DDD+número" (homologação) | **Só dígitos, com DDI 55** (ex.: `5591988887777`), porque o Telegram envia o contato com código do país e a comparação precisa bater | [T] |
| D32 | Endereço como TEXT único × RN19 "concatenar rua, número, bairro, cidade, UF" × formulário B2B com CEP | Endereço **estruturado** (`cep`, `logradouro`, `numero`, `complemento`, `bairro`, `cidade`, `uf`) + `latitude`/`longitude`. O texto completo é derivado | [K] |
| D33 | Formulário B2B pede nome fantasia, IE e perfil comercial, que não estão na tabela | Acrescentados em `clientes` (opcionais): `nome_fantasia`, `inscricao_estadual`, `perfil_comercial` (`PRE_PAGO`, `FATURADO_QUINZENAL`, `FATURADO_MENSAL`), `data_nascimento` | [K] |
| D34 | Erros de digitação nos nomes da doc (`lat_fornecedor` em clientes, `horario_fornececedores`, `hora_iniciao_intervalo`, `controle_entegas_id`, `cave_pix-sede`, `cnpj-empresa`) | Nomes corrigidos no [dicionário de dados](dominio/dicionario-de-dados.md) | [K] |
| D35 | Master criado por "linha manual na planilha" | **Comando de bootstrap** (`wb bootstrap-master`) que só roda se não existir Master; depois o dono homologa pelo `/setup_master` com contato nativo. **Só um Master** | [T] |

## Frota e configurações

| # | Conflito | Decisão | Origem |
|---|---|---|---|
| D36 | Status do veículo: ATIVO/EM_MANUTENCAO/INATIVO × máquina ATIVO_DISPONIVEL/EM_ROTA/MANUTENCAO/BAIXADO | **Máquina:** `ativo_disponivel`, `em_rota`, `manutencao`, `baixado` | [K] |
| D37 | Campos do veículo: `modelo_marca` × marca, modelo, ano, km inicial, entregador responsável | União: `placa`, `marca`, `modelo`, `ano_fabricacao`, `tipo_veiculo`, `tipo_propriedade`, `odometro_inicial`, `odometro_atual`, `entregador_responsavel_id`, `status_veiculo` | [K] |
| D38 | Exclusão física de veículo (Master) | Permitida só se o veículo não tiver gastos, entregas nem viagens; caso contrário, vira `baixado` | [K] |
| D39 | Duas versões de `configuracoes_sistema` (frete/PIX/sede × horários/manutenção/raio/tempo de preparo) | **União das duas** + `velocidade_media_kmh` e `fator_rota` (para o tempo estimado, [ADR 0004](adr/0004-geocodificacao.md)) | [K][T] |
| D40 | "Token do Bot Telegram (campo oculto)" na tabela de configurações | **Fora do banco.** Segredo fica só em variável de ambiente | [T] |
| D41 | `log_sistema` é usado nos fluxos (frota, configurações, Master), mas nunca foi definido | Tabela `log_sistema` criada com os campos que os próprios esboços usam (`data_hora`, `usuario_id`, `perfil_usuario`, `acao`, `detalhes`) | [K] |
| D42 | Hodômetro com modelo próprio em planilha (Viagens, Veiculos, Tracker, EstadoAtual, Config) | Vira o submódulo `fleet.odometer` com as tabelas `frota_viagens`, `frota_rastreio` e `frota_posicao_atual`. Veículo = `frota_veiculos` e config = `configuracoes_sistema` | [E][K] |

## Tecnologia (o que muda só no "como")

| Antes (Apps Script) | Agora |
|---|---|
| Aba = tabela; ID por "maior valor + 1" | Tabela Postgres; `bigint generated always as identity` |
| `DB.gs` como único acesso à planilha | **Repositórios** na camada `infrastructure`; o domínio não conhece SQL |
| "Transação simulada" com try/catch | **Transação real** (`BEGIN/COMMIT/ROLLBACK`) e `SELECT … FOR UPDATE` nos lotes PEPS |
| `google.script.run` | API REST FastAPI (`/api/v1/...`) consumida pelo painel React e pelo Mini App |
| `doPost` recebendo update do Telegram | Endpoint `POST /telegram/webhook/{secret}` com `X-Telegram-Bot-Api-Secret-Token` |
| Aba `sessoes_bot` | Tabela `sessoes_bot` (estado da FSM) + carrinho em `payload_temp` (JSONB) |
| Polling `setInterval` no painel | **Supabase Realtime** (mudanças em `pedidos`, `controle_entrega`) |
| Upload "para o servidor" (RN23) | **Supabase Storage** (bucket privado `comprovantes`, URL assinada) |
| Fórmulas de BI na planilha / Looker Studio | Views SQL + páginas de relatório no painel |
| Gatilhos de tempo do Apps Script | **pg_cron** (expiração de leads, recebimentos atrasados, lotes vencidos) |

## Equivalência de status do pedido

| Oficial (snake_case) | Tabela v1.1 | Painel/KDS | Fluxo entrega/manufatura |
|---|---|---|---|
| `pedido_em_criacao` | — | — | carrinho |
| `pedido_pendente` | PENDENTE | RECEBIDO | — |
| `pedido_aguardando_pagamento` | — | — | — |
| `pedido_pago` | — | — | "Pago / Aprovado" |
| `pedido_em_producao` | EM_PRODUCAO | EM_PREPARACAO | — |
| `pedido_pronto_para_entrega` | — | PRONTO | PRONTO_PARA_ENTREGA |
| `pedido_saiu_para_entrega` | SAIU_PARA_ENTREGA | EM_ROTA | EM_ROTA |
| `pedido_retido_logistica` | — | RETIDO_LOGISTICA | RETIDO_LOGISTICA |
| `pedido_concluido` | CONCLUIDO | FINALIZADO | FINALIZADO |
| `pedido_cancelado` | CANCELADO | — | — |
