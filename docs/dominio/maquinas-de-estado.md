# Máquinas de estado

As duas máquinas principais (**Cadastro** e **Pedido**) gravam cada transição em `historico_estados` (RN-HE). As outras (entrega, veículo, lote, colaborador, OP, operação) usam o próprio campo de status e os logs do contexto.

Implementação: cada máquina é uma **tabela de transições declarativa** no domínio (`from`, `evento`, `to`, `guarda`). Um único método `transition(evento, contexto)` valida, muda o estado e devolve o evento de domínio. Transição fora da tabela → erro `TRANSICAO_INVALIDA`, gravado com `sucesso = false`.

---

## Máquina de Cadastro (T01–T11)

Princípio da v3.0 da doc: **o telefone é a chave mestra.** O telefone que o Telegram envia (contato nativo) *é* o telefone do cadastro; não existe estado de divergência (`divergencia_telefone` e "recomeçar com outro número" foram abolidos).

```mermaid
stateDiagram-v2
    [*] --> lead_web_parcial: T01 formulario_web_submetido
    [*] --> lead_telegram_parcial: T03 telegram_compartilhou_numero (telefone novo)
    [*] --> cliente_ativo: T06 login (telefone de cliente ativo)
    lead_web_parcial --> lead_telegram_parcial: T02 telegram_compartilhou_numero
    lead_telegram_parcial --> lead_telegram_parcial: T04 usuario_enviou_dado (loop)
    lead_telegram_parcial --> cliente_ativo: T05 usuario_confirmou_todos_dados
    lead_web_parcial --> cancelado: T07
    lead_telegram_parcial --> cancelado: T07
    lead_web_parcial --> expirado: T08 (24h, job)
    lead_web_parcial --> bloqueado_seguranca: T10 (≥5 falhas)
    lead_telegram_parcial --> bloqueado_seguranca: T10
    bloqueado_seguranca --> lead_telegram_parcial: T11 gestor desbloqueia
    cliente_ativo --> [*]
```

| Estado | Tipo | Significado |
|---|---|---|
| `lead_web_parcial` | inicial | Nome, e-mail e telefone pelo formulário web. Aguarda o Telegram. **TTL 24h.** Ninguém mais usa o telefone |
| `lead_telegram_parcial` | inicial | Telefone validado no Telegram, `telegram_chat_id` vinculado; coleta em andamento |
| `cliente_ativo` | final | Cadastro 100%: nome, e-mail, telefone, chat_id, endereço **com coordenada**. Pedidos liberados |
| `cancelado` | final | Desistência. Telefone reservado por 30 dias; depois, anonimização |
| `bloqueado_seguranca` | final* | Fraude ou atividade suspeita. Só Gestor/Master desbloqueia (T11) |
| `expirado` | final | Lead web não validou em 24h. Telefone liberado |

| ID | De → Para | Evento | Canal | Condição / ações |
|---|---|---|---|---|
| T01 | ∅ → lead_web_parcial | `formulario_web_submetido` | PAINEL_WEB | nome ≥ 3, e-mail válido, telefone válido e **inexistente**. Grava lead, `expira_em = +24h`, mostra QR/link `t.me/<bot>` e o aviso "use o MESMO telefone". 201 |
| T02 | lead_web_parcial → lead_telegram_parcial | `telegram_compartilhou_numero` | BOT | contato nativo (`contact.user_id == from.id`); telefone = lead; não expirado. Vincula chat_id, dá boas-vindas e começa a coleta |
| T03 | ∅ → lead_telegram_parcial | `telegram_compartilhou_numero` | BOT | telefone não existe. Cria lead e pergunta o nome |
| T04 | lead_telegram_parcial ↺ | `usuario_enviou_dado` | BOT | dado válido em campo ainda vazio. Salva, recalcula `percentual_cadastro`, faz a próxima pergunta. Único caso com estado anterior = novo. `dados_contexto.campo_coletado` |
| T05 | lead_telegram_parcial → cliente_ativo | `usuario_confirmou_todos_dados` | BOT | 100% dos obrigatórios. Valida CPF/CNPJ se informado e geocodifica (RN19). Boas-vindas, notifica o gestor, libera pedidos |
| T06 | ∅ → cliente_ativo (login) | `telegram_compartilhou_numero` | BOT | telefone de cliente ativo. **Não muda estado**, só atualiza chat_id/último acesso e mostra o menu |
| T07 | lead_* → cancelado | `usuario_solicitou_cancelamento` | BOT/PAINEL_WEB | confirmação do usuário; motivo em `dados_contexto` |
| T08 | lead_web_parcial → expirado | `sistema_detectou_expiracao` | SISTEMA | job a cada 1h; 24h sem chat_id. Libera telefone, notifica gestor |
| T09 | (não transiciona) | `formulario_web_submetido_com_telefone_existente` | PAINEL_WEB | telefone existe e não está expirado/cancelado → **409** com mensagem genérica ("Este telefone já está cadastrado. Se é você, acesse nosso bot"). Grava `sucesso = false`, IP em `dados_contexto`, incrementa `tentativas_falhas` |
| T10 | lead_* → bloqueado_seguranca | `sistema_detectou_atividade_suspeita` | SISTEMA | `tentativas_falhas ≥ 5`. Bloqueia e notifica o gestor |
| T11 | bloqueado_seguranca → lead_telegram_parcial | `gestor_autorizou_desbloqueio` | PAINEL_WEB | `executor_id` Gestor/Master obrigatório; motivo ≠ fraude comprovada. Envia link para continuar |

**Busca pelo telefone no `/start`** (ordem de decisão do bot):
```
não achou                     → T03 (novo cadastro)
lead_web_parcial (no prazo)   → T02
lead_telegram_parcial         → retoma a coleta de onde parou
cliente_ativo                 → T06 (login)
cancelado (≤30d) / bloqueado  → acesso negado
expirado / cancelado (>30d)   → T03 (telefone liberado)
```

Campos obrigatórios para `cliente_ativo`: nome, e-mail, telefone, telegram_chat_id, endereço com coordenada. Opcionais: CPF/CNPJ, data de nascimento, observações, dias e horário preferenciais. O aceite dos termos (LGPD) é uma pergunta obrigatória do loop T04.

---

## Máquina de Pedidos (P01–P08)

```mermaid
stateDiagram-v2
    [*] --> pedido_em_criacao: P01 pedido_iniciado
    pedido_em_criacao --> pedido_pendente: P02 pedido_confirmado (RN12)
    pedido_pendente --> pedido_aguardando_pagamento: P03 nota_gerada (PIX, RN22.2)
    pedido_aguardando_pagamento --> pedido_pago: P04 pagamento_confirmado (RN14)
    pedido_pago --> pedido_em_producao: P05 producao_iniciada (RN10)
    pedido_pendente --> pedido_em_producao: P05b producao_iniciada (pago na entrega / faturado, RN10)
    pedido_em_producao --> pedido_pronto_para_entrega: P05c preparo_concluido
    pedido_pronto_para_entrega --> pedido_saiu_para_entrega: P06 entrega_despachada (RN11.2)
    pedido_saiu_para_entrega --> pedido_concluido: P07 entrega_confirmada_csp
    pedido_saiu_para_entrega --> pedido_retido_logistica: P07b entrega_estornada
    pedido_retido_logistica --> pedido_saiu_para_entrega: P06 novo despacho (novo CSP)
    pedido_concluido --> [*]
    pedido_cancelado --> [*]
```
P08 (`pedido_cancelado`) pode sair de qualquer estado não final; a partir de `pronto_para_entrega` só Master (RN11). Também é permitido cancelar um `pedido_concluido` (devolução), só Master, com estorno (RN11.1).

| ID | De → Para | Evento | Quem dispara | Efeitos |
|---|---|---|---|---|
| P01 | ∅ → em_criacao | `pedido_iniciado` | cliente (bot), vendedor (bot), cozinha/gestor (painel) | carrinho em `sessoes_bot.payload_temp` (bot) ou rascunho (painel). **Invisível para a cozinha** |
| P02 | em_criacao → pendente | `pedido_confirmado` | quem criou | grava pedido + itens (preços congelados, RN09), calcula frete (RN20), abre recebimento (RN12). Painel recebe via Realtime com alerta sonoro |
| P03 | pendente → aguardando_pagamento | `nota_gerada` | sistema (forma = PIX) | nota de cobrança + BR Code (RN22.2) |
| P04 | aguardando_pagamento → pago | `pagamento_confirmado` | Master (aprova comprovante, RN23) ou webhook (RN21) | recebimento PAGO, extrato (RN14) |
| P05 | pago → em_producao | `producao_iniciada` | cozinha/gestor | trava + baixa (RN10) |
| P05b | pendente → em_producao | `producao_iniciada` | cozinha/gestor | só se forma ∈ {DINHEIRO, CREDITO, DEBITO} ou FATURADO aprovado ([D13](../decisoes-de-consolidacao.md)) |
| P05c | em_producao → pronto_para_entrega | `preparo_concluido` | cozinha | OP automática → `concluida`; itens **retidos na expedição** (não voltam ao catálogo). RETIRADA_BALCAO: avisa o cliente para retirar |
| P06 | pronto_para_entrega/retido → saiu_para_entrega | `entrega_despachada` | cozinha/gestor (painel) | cria/ativa `controle_entrega`, gera CSP, notifica o cliente (RN11.2) e os entregadores |
| P07 | saiu_para_entrega → concluido | `entrega_confirmada_csp` | entregador (bot) | CSP confere; entrega `entregue`; recebimento: DINHEIRO/cartão → PAGO (RN14); `log_entregas` |
| P07b | saiu_para_entrega → retido_logistica | `entrega_estornada` | entregador (bot) | motivo obrigatório; entrega `estornada`; alerta vermelho no painel |
| P07c | pronto_para_entrega → concluido | `retirada_confirmada` | cozinha/gestor | só RETIRADA_BALCAO; pagamento no balcão → PAGO |
| P08 | não final → cancelado | `pedido_cancelado` | ver RN11 | estorno em cascata (RN11.1); motivo em `dados_contexto` |

---

## Entrega e entregador (bot)

```mermaid
stateDiagram-v2
    [*] --> em_processamento: pedido em produção
    em_processamento --> aguardando_aceite: despacho (CSP gerado)
    aguardando_aceite --> aceita: [Aceitar corrida] (primeiro aceite trava)
    aceita --> em_deslocamento: [Rota para o cliente]
    em_deslocamento --> entregue: CSP correto
    em_deslocamento --> estornada: [Estornar] + motivo
    entregue --> [*]
    estornada --> [*]
```
Estados da **sessão do entregador** (FSM do bot): `ENTREGADOR_OCIOSO → AGUARDANDO_ACEITE → CORRIDA_ACEITA → EM_DESLOCAMENTO → (AGUARDANDO_CSP | AGUARDANDO_MOTIVO_ESTORNO) → ENTREGADOR_OCIOSO`. Ao aceitar, o entregador escolhe o veículo (só `ativo_disponivel`, que passa a `em_rota`). Entrega `entregue`/`estornada` é imutável; qualquer comando posterior é rejeitado.

## Colaborador (homologação)

```mermaid
stateDiagram-v2
    [*] --> provisionado: Master/Gestor cadastra no painel (chat_id NULL)
    provisionado --> homologado: bot recebe contato nativo + telefone confere + ATIVO
    homologado --> desativado: status INATIVO/SUSPENSO (bloqueio imediato no bot)
    desativado --> homologado: reativado no painel
```
Estados da sessão de quem ainda não foi identificado: `AGUARDANDO_AUTENTICACAO` (trava tudo até receber o contato) → `VALIDANDO_DADOS` → `HOMOLOGADO_OK` (menu do perfil) ou "ACESSO NEGADO". O Master segue o mesmo caminho pelo comando `/setup_master`, partindo de `MASTER_PENDENTE` (criado pelo bootstrap) para `MASTER_ATIVO`.

## Veículo

`ativo_disponivel ⇄ em_rota` (aceite/fim da entrega) · `ativo_disponivel ⇄ manutencao` (painel; oculto no bot) · `* → baixado` (Master). Exclusão física só sem histórico ([D38](../decisoes-de-consolidacao.md)).

## Lote de estoque

`disponivel → esgotado` (saldo zerado pelo PEPS) · `disponivel → retido_vencido` (validade vencida ou problema de qualidade: sai da fila do PEPS e alerta o Gestor).

## Ordem de produção

`pendente → concluida` (RN07 executada) · `pendente → cancelada`.

## Operação da empresa

`OPERANDO ⇄ EM_MANUTENCAO` (Master). Em manutenção, ou fora do horário de funcionamento, o bot mostra a `mensagem_manutencao` e recusa novos pedidos e cadastros; colaboradores continuam operando.
