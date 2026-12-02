# Perfis e permissões

Fonte: matriz do **Mapa v1.2** ([D01, D02, D03](../decisoes-de-consolidacao.md)) com os nomes de tabela corrigidos (no PDF, "quadras" = fornecedores e "Órgãos" = horários) e a regra "financeiro só Master".

## Perfis e canais

| Perfil | Quem é | Painel web | Bot Telegram |
|---|---|:---:|:---:|
| **MASTER** | Dono. Acesso irrestrito; **único** no sistema | ✅ | ✅ |
| **GESTOR** | Gerência: produção, estoque, cadastros, frota, triagem de pedidos | ✅ | ✅ (alertas e consultas) |
| **COZINHA** | Recebe e processa pedidos (balcão, telefone, WhatsApp), produção e expedição | ✅ | ❌ |
| **VENDEDOR** | Atendimento externo: cadastra clientes e registra pedidos | ❌ | ✅ |
| **AJUDANTE** | Equipe de apoio; existe só para cadastro/folha | ❌ | ❌ |
| **ENTREGADOR** | Logística externa; só a própria rota | ❌ | ✅ |
| **CLIENTE CADASTRADO** | `cliente_ativo`; faz e acompanha pedidos | ❌ | ✅ |
| **CLIENTE PRÉ-CADASTRADO** | `lead_*`; só o fluxo de cadastro | ❌ | ✅ (2 ações) |
| **LEAD** | Visitante do formulário público | só `/cadastro` | ❌ |

## Como a permissão é aplicada

1. **Identidade.** No painel: JWT do Supabase Auth; os claims `perfil` e `colaborador_id` vêm de um *custom access token hook*. **Só MASTER, GESTOR e COZINHA recebem o escopo `web_panel`.** No bot: o `telegram_chat_id` resolve o colaborador ou o cliente (sessão em `sessoes_bot`). Colaborador `INATIVO`/`SUSPENSO` perde o acesso na hora.
2. **Caso de uso.** Todo caso de uso recebe um `Actor` (perfil + ids) e checa a política (`Policy.require(actor, recurso, acao)`). É a barreira principal, testada por unidade. O equivalente antigo era `Auth.verificarEscopo`.
3. **Escopo por dono.** Cliente só vê e altera o próprio registro, pedidos e recebimentos (`WHERE cliente_id = actor.cliente_id`). Entregador só vê entregas atribuídas a ele ou disponíveis para aceite.
4. **Campos filtrados.** Respostas para COZINHA, VENDEDOR, ENTREGADOR e CLIENTE usam *schemas* próprios, **sem** `custo_unitario`, `custo_operacional`, `percentual_lucro`, `estoque_minimo` nem ficha técnica. O entregador nunca recebe valores do pedido, exceto o "valor a cobrar" quando a forma é DINHEIRO/CARTÃO.
5. **RLS.** Ligada em todas as tabelas: protege a leitura direta do painel (Realtime) e é a defesa em profundidade se a API tiver falha.
6. **Auditoria.** Tentativa negada → `log_sistema` (`TENTATIVA_ACESSO_NEGADO`). Toda ação do Master → `log_sistema`.

## Matriz CRUD (C criar · R ler · U alterar · D apagar · — sem acesso)

| Tabela | MASTER | GESTOR | COZINHA | VENDEDOR | ENTREGADOR | CLIENTE |
|---|---|---|---|---|---|---|
| colaboradores | CRUD¹ | CRU² | R³ | R³ | — | — |
| clientes | CRUD | CRU | RU⁴ | CRU | — | RU (próprio) |
| fornecedores | CRUD | CRU | R | — | — | — |
| horario_fornecedores | CRUD | CRU | R | — | — | — |
| produtos | CRUD | CRU | R | R | — | R (públicos) |
| composicao_manufaturados | CRUD | CRUD | R | — | — | — |
| precificacao_e_estoque | CRUD | RU⁵ | R⁶ | R⁶ | — | — |
| entradas_estoque | CRUD | CRU⁷ | — | — | — | — |
| baixas_estoque | CRUD | CR | CR | — | — | — |
| registro_producao | CRUD | CRU | CRU | — | — | — |
| insumos_consumidos_producao | R | R | — | — | — | — |
| pedidos | CRU·D lógico | CRU | CRU | CRU | R (logístico) | CR (próprios) |
| itens_pedido | CRUD⁸ | CRUD⁸ | CRU⁸ | CRU⁸ | — | CR (próprios) |
| controle_entrega | CRUD | CRU | CRU | R | RU (próprias) | R (status próprio) |
| financeiro_recebimentos | CRUD | R⁹ | R⁹ | R⁹ | — | R (próprio) |
| financeiro_pagamentos | CRUD | — ¹⁰ | — | — | — | — |
| financeiro_extrato_fluxo | R | — | — | — | — | — |
| frota_veiculos | CRUD¹¹ | CRU | — | — | R (próprios) | — |
| frota_gastos | CRUD | CRU | — | — | CR (próprios) | — |
| frota_viagens / rastreio / posicao | R | R | — | — | CR (próprias) | — |
| configuracoes_sistema | RU | R | — | — | — | — |
| log_* e historico_estados | R | R | R (log_pedidos) | — | R (log_entregas próprio) | — |
| log_sistema | R | — | — | — | — | — |

Notas:
1. Só o Master cria/edita GESTOR e gerencia permissões. **Ninguém cria MASTER** (bootstrap). `telegram_chat_id` não é editável por humano.
2. Gestor cadastra COZINHA, VENDEDOR, AJUDANTE e ENTREGADOR; não exclui; não altera salário/custo-hora (campos visíveis só para o Master).
3. Só nome e função (dropdown de responsável e de entregador).
4. Dados de entrega.
5. Gestor altera `estoque_minimo` e preço operacional; `custo_unitario` é sempre do sistema.
6. Só `preco_venda` e `estoque_atual`.
7. Gestor lança notas, mas **não altera nem apaga** nota consolidada (correção só pelo Master, com log).
8. Itens só mudam em `em_criacao`/`pendente`; depois de `em_producao`, nada é removido.
9. Só o status do pagamento (sinal verde/vermelho da trava RN10 na triagem). Aprovar comprovante é do Master.
10. Contas a pagar nascem automaticamente das entradas (RN13) e dos gastos de frota (RN15) que o Gestor lança; ele não cria despesa manual nem liquida.
11. Exclusão física de veículo só sem histórico ([D38](../decisoes-de-consolidacao.md)).

## Ações por perfil e canal

### MASTER — painel + bot
Tudo do Gestor e mais: financeiro (aprovar comprovante, liquidar, despesa manual, extrato, saldo), configurações, permissões, cancelar pedido avançado, exclusão física, correção de notas, desbloqueio de cliente (T11). No bot: `/setup_master` (homologação) e os mesmos alertas do Gestor.

### GESTOR — painel + bot
Painel: triagem de pedidos (Kanban), produção, estoque (entradas, baixas, lotes, alertas), fichas técnicas, cadastros (clientes, fornecedores, colaboradores operacionais), frota (veículos, gastos, Cep), desbloqueio de cliente (T11), perfil comercial faturado. Bot: alertas (novo pedido, estorno de entrega, estoque baixo, novo cliente, lead expirado) e resumo do dia.

### COZINHA — painel
Kanban de pedidos, abertura manual de pedido (balcão/telefone/WhatsApp), KDS (iniciar produção, concluir preparo), expedição (despachar, acompanhar entregas, ver estornos), baixas de estoque, OP antecipada. Cancelamento só até `em_producao`.

### VENDEDOR — bot
Cadastrar cliente (inicia o lead e envia o link do bot para o cliente concluir com o próprio telefone), consultar catálogo e disponibilidade, montar pedido para um cliente ativo, acompanhar pedidos que registrou. Sem custos, sem produção, sem estoque para escrita.

### ENTREGADOR — bot (+ Mini App do hodômetro)
Ver corridas disponíveis, aceitar, rota (link Google Maps/Waze com as coordenadas), confirmar com CSP, estornar com motivo, extrato do dia (entregas e valor em mãos), iniciar/encerrar viagem no hodômetro, lançar gasto do próprio veículo (combustível, com foto opcional).

### CLIENTE CADASTRADO — bot
Novo pedido, meus pedidos/acompanhar, catálogo, atualizar cadastro, financeiro (status dos próprios pagamentos), enviar comprovante, ajuda.

### CLIENTE PRÉ-CADASTRADO — bot
Só o loop de cadastro: **concluir cadastro** e **cancelar cadastro**. Sessão com TTL de 30 min sem interação; o lead continua retomável dentro das regras da máquina.

### LEAD — formulário web público
`POST /api/v1/leads` (nome, e-mail, telefone). Nenhuma tabela de negócio. Rate limit por IP + captcha (Cloudflare Turnstile) para conter a T09.
