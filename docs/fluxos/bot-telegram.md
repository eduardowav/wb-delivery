# Bot do Telegram

> Teste: **@wbdeliverytest_bot**. Produção: bot a criar no lançamento (nome a definir; a doc original usava "@WBDeliveryBot").


O Telegram é a **única tecnologia mantida** do projeto original. O bot é uma "porta de entrada" (como a API web): ele traduz mensagens em casos de uso e nunca contém regra de negócio.

## Arquitetura do bot

| Item | Decisão |
|---|---|
| Recebimento | **Webhook** `POST /telegram/webhook` na API (Render), validado pelo header `X-Telegram-Bot-Api-Secret-Token`. Em desenvolvimento local: *long polling* |
| Biblioteca | `aiogram` 3 (assíncrona, roteadores, filtros; FSM própria persistida em `sessoes_bot`) |
| Idempotência | `update_id` já processado é ignorado (o Telegram reenvia se demorar) |
| Resposta rápida | O webhook responde 200 em < 1 s; envios pesados (QR, notificações a vários entregadores) vão pela outbox |
| UX | **Botões inline** sempre que possível; o bot **edita a mesma mensagem** (`editMessageText`/`editMessageReplyMarkup`) para dar efeito de "troca de tela" e manter o chat limpo |
| Despachante | `Atendimento.processar(update)` → carrega a sessão → resolve o perfil → roteia pelo `estado_atual` |
| Identidade | `telegram_chat_id` → colaborador ou cliente. Sem vínculo → fluxo de identificação |
| Segurança | Contato só é aceito via botão nativo e se `contact.user_id == from.id`. Número digitado em texto é rejeitado |
| Horário/manutenção | Antes de iniciar pedido ou cadastro, consulta `configuracoes_sistema` |
| Mini App | Botão `web_app` abre `app.<dominio>/mini/hodometro`; o backend valida o `initData` assinado do Telegram |

## Entrada: `/start`

```mermaid
flowchart TD
    S[/start ou primeira mensagem/] --> K{chat_id conhecido?}
    K -- colaborador ATIVO --> MC[Menu do perfil]
    K -- cliente_ativo --> MCL[Menu principal do cliente]
    K -- lead_telegram_parcial --> RET[Retoma a coleta]
    K -- não --> P[Pede contato nativo<br/>📱 Compartilhar meu número]
    P --> V{contact.user_id == from.id?}
    V -- não --> N1[Recusa: contato de outra pessoa]
    V -- sim --> B{telefone em colaboradores ATIVO?}
    B -- sim --> H[Homologa: grava chat_id → Menu do perfil]
    B -- não --> C{telefone em clientes?}
    C -- não --> T03[T03: novo lead → pergunta nome]
    C -- lead_web_parcial --> T02[T02 → coleta]
    C -- cliente_ativo --> T06[T06 login → menu]
    C -- bloqueado/cancelado≤30d --> N2[Acesso negado]
```

Mensagens da homologação (texto da doc):
- **T1:** "Olá! Seja bem-vindo ao WB Delivery. Para liberar suas ferramentas, precisamos confirmar o seu número. Toque no botão abaixo." `[📱 Compartilhar meu número]`
- **T2 (sucesso):** "✅ Homologação concluída! Vínculo para: {nome} · Função: {função}. Suas opções já estão no menu."
- **T3 (falha):** "⛔ Acesso negado. Seu número (+55…) não está autorizado como colaborador ativo. Se você é da equipe, fale com o gerente."

## Cliente pré-cadastrado — loop de cadastro (T04)

Ordem das perguntas (só as que faltam): **nome → e-mail → CEP → número/complemento → confirma endereço (ou 📍 enviar localização) → CPF/CNPJ (opcional, "pular") → aceite dos termos e da política de privacidade → revisão**.

Menu de apoio (sempre visível): `📋 Revisar cadastro` · `✅ Finalizar cadastro` · `❌ Cancelar`.
- Endereço não localizado: "Endereço não localizado, por favor confira o número e o bairro." `[📍 Enviar minha localização]` `[✏️ Digitar de novo]`
- Cada resposta válida grava T04 com `campo_coletado` (funil RN-HE11).
- Finalizar → T05 → "Cadastro concluído! 🎉" + menu principal.

## Cliente cadastrado

**Menu principal:** `🛒 Novo pedido` · `📦 Meus pedidos (n)` · `📖 Catálogo` · `👤 Meu cadastro` · `💳 Financeiro` · `❓ Ajuda`

Estados da sessão: `MENU_PRINCIPAL → PEDIDO_EM_CRIACAO → PEDIDO_REVISAO → PEDIDO_PAGAMENTO → PEDIDO_AGUARDANDO_PAGAMENTO → PEDIDO_COMPROVANTE → MEU_PEDIDO_STATUS`.

| Tela | Conteúdo | Botões |
|---|---|---|
| 1. Home | "Olá, {nome}! Cadastro #{id}" | menu principal |
| 2. Catálogo | produtos vendáveis com preço (campos públicos), paginado (8 por página); "Seu carrinho: {n} itens · R$ {x}" | um botão por produto · `◀ Voltar` `Próximo ▶` · `🛒 Ver carrinho` |
| 3. Quantidade | produto, preço unitário, quantidade selecionada | `-10` `-1` `+1` `+10` · `+50` `+100` (perfil faturado) · `✏️ Digitar` · `📥 Adicionar` · `❌ Cancelar` |
| 4. Carrinho (RN09) | itens, subtotais, **frete (RN20)**, total | `➕ Adicionar mais` · `📍 Endereço: {resumo} (trocar)` · `💳 Pagamento` · `🗑️ Esvaziar` |
| 5. Pagamento | total | `⚡ PIX` · `💵 Dinheiro na entrega` · `💳 Cartão na entrega` · `📅 Faturado` (só perfil aprovado) · `🏪 Retirar no balcão` · `◀ Voltar` |
| 6. Confirmado (P02) | "Pedido #{n} confirmado · Total R$ {x} · Status: ⏳ Pendente". **Sem CSP aqui** ([D08](../decisoes-de-consolidacao.md)) | `🔄 Atualizar status` · `🏠 Menu` |
| 6a. Nota PIX (P03) | itens, total, QR (imagem) + copia-e-cola, instrução da RN22.2 | `📋 Copiar código PIX` · `📎 Enviar comprovante` |
| 6b. Comprovante (RN23) | recebe foto/PDF → "Comprovante recebido! Estamos conferindo." | — |
| 7. Saiu para entrega (RN11.2) | mensagem com tempo estimado e **CSP** | — |

Regras do carrinho: fica em `sessoes_bot.payload_temp` até o clique final; o preço mostrado é o vigente e congela só no P02. Se o preço mudar antes da confirmação, o carrinho mostra o novo valor e avisa.

Status amigáveis: em_criacao "🛒 Montando" · pendente "⏳ Recebido" · aguardando_pagamento "💳 Aguardando pagamento" · pago "✅ Pago" · em_producao "👨‍🍳 Em preparo" · pronto "📦 Pronto" · saiu "🛵 A caminho" · retido "⚠️ Tivemos um problema na entrega, vamos falar com você" · concluido "🎉 Entregue" · cancelado "❌ Cancelado".

## Vendedor

Menu: `👤 Cadastrar cliente` · `🛒 Pedido para cliente` · `📖 Catálogo e disponibilidade` · `📦 Meus pedidos registrados`.
- **Cadastrar cliente:** coleta nome, e-mail e telefone (como o formulário web, T01). O cliente recebe o link do bot e conclui com **o próprio telefone** (T02). O vendedor nunca homologa o Telegram de outra pessoa.
- **Pedido para cliente:** busca por telefone ou nome entre clientes `cliente_ativo` → mesmo fluxo das telas 2–5 → `pedidos.colaborador_id = vendedor`, `canal_origem = BOT_TELEGRAM`. O cliente recebe a confirmação no próprio chat.

## Entregador

Menu: `🏍️ Corridas disponíveis` · `📍 Minha rota atual` · `🧭 Hodômetro` (Mini App) · `⛽ Lançar gasto` · `📊 Meu extrato do dia`.

| Estado | Mensagem | Botões |
|---|---|---|
| `AGUARDANDO_ACEITE` (push) | "📦 NOVA ENTREGA · 🏢 {cliente} · 📍 {bairro/endereço} · 📞 {telefone} · 📝 {obs}". Sem valores, exceto "💵 Cobrar R$ {x}" se for na entrega | `🤝 Aceitar corrida` |
| (aceitar) | "Qual veículo?" (só `ativo_disponivel` dele) | um botão por veículo |
| `CORRIDA_ACEITA` | "📦 Pedido em andamento · {cliente} · {endereço}" | `🗺️ Rota para o cliente` (link maps com coordenadas) |
| `EM_DESLOCAMENTO` | "Você está no endereço do cliente." | `✅ Confirmar entrega` · `❌ Estornar entrega` |
| `AGUARDANDO_CSP` | "🔑 Peça ao cliente o código de 4 caracteres (ex.: A123) e digite aqui." → depois pede o nome de quem recebeu | — |
| `AGUARDANDO_MOTIVO_ESTORNO` | "⚠️ Selecione o motivo:" | `🚫 Não localizado` `🚪 Ninguém atendeu` `🔑 Sem CSP` `🙅 Recusado` `↩️ Devolvido` |

Se outro entregador aceitar primeiro: "Esta corrida já foi aceita por outro entregador." (o card é editado e os botões somem).

## Gestor e Master

Menu: `📊 Resumo do dia` · `🔔 Alertas` · `📦 Pedidos em andamento` · `⚠️ Estornos`. Notificações automáticas: novo pedido, comprovante recebido (Master), entrega estornada, estoque baixo, novo cliente, lead expirado, tentativa de fraude. Ações críticas (aprovar pagamento, cancelar, desbloquear) ficam no **painel web**; o bot traz o link direto.

Master: `/setup_master` (bootstrap, [processos.md](processos.md#bootstrap-do-master)).

## Comandos

| Comando | Quem | O quê |
|---|---|---|
| `/start` | todos | entrada e identificação |
| `/menu` | identificados | volta ao menu do perfil |
| `/cancelar` | todos | sai do fluxo atual (limpa `payload_temp`) |
| `/ajuda` | todos | contato da empresa e explicação rápida |
| `/setup_master` | dono | homologação inicial do Master |
| `/privacidade` | clientes | política e pedido de exclusão de dados (LGPD) |
