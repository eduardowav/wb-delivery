# Requisitos — histórias de usuário

Formato: **Como** perfil, **quero** ação, **para** benefício. Os critérios de aceite (CA) viram testes. A fase segue o Mapa v1.2 ([roadmap.md](roadmap.md)).

## Fase 1 — Base (fluxo mínimo de venda pelo painel)

**US-01 Bootstrap do Master.** Como dono, quero criar o primeiro Master por comando, para começar sem tela pública.
- CA1 `wb bootstrap-master` cria o Master se não existir; uma segunda execução falha sem alterar nada.
- CA2 Convite de acesso ao painel enviado por e-mail (Supabase Auth).

**US-02 Login no painel.** Como Master/Gestor/Cozinha, quero entrar com e-mail e senha (ou Telegram), para operar a retaguarda.
- CA1 Só MASTER, GESTOR e COZINHA recebem `web_panel`; outros perfis recebem 403.
- CA2 Colaborador INATIVO não entra.

**US-03 Configurações da empresa.** Como Master, quero cadastrar sede, PIX, frete e horário, para o sistema calcular frete e cobrança.
- CA1 Endereço da sede geocodificado (RN19); sem coordenada, não salva.
- CA2 Taxas ≥ 0; CNPJ válido; registro em `log_sistema`.

**US-04 Cadastro de colaboradores.** Como Master/Gestor, quero cadastrar a equipe, para que ela use o painel e o bot.
- CA1 CPF válido e único (RN01); telefone salvo como dígitos com 55 (RN02).
- CA2 Gestor não cria GESTOR/MASTER nem vê salário.
- CA3 `telegram_chat_id` não é editável.

**US-05 Cadastro de clientes no painel.** Como Gestor/Cozinha, quero cadastrar e editar clientes, para registrar pedidos de balcão/telefone.
- CA1 CPF/CNPJ válido e único quando informado; telefone único.
- CA2 CEP autopreenche; sem coordenada não salva; pino arrastável.
- CA3 Alterar telefone zera o Telegram (aviso na tela).

**US-06 Produtos e precificação.** Como Master/Gestor, quero cadastrar produtos comprados e manufaturados com preço, para vendê-los.
- CA1 Tipo COMPRADO/MANUFATURADO + vendável; manufaturado vendável exige ficha técnica.
- CA2 Preço sugerido = (custo + operacional) × (1 + lucro%); preço de venda editável pelo Master.

**US-07 Pedido manual.** Como Cozinha/Gestor, quero abrir um pedido para um cliente, para registrar vendas fora do bot.
- CA1 Preço do item congelado na inclusão (RN09); total = itens + frete.
- CA2 Frete: 4,3 km → R$ 0,00; 8,5 km → R$ 8,50 (RN20, padrões).
- CA3 Confirmar cria o recebimento PENDENTE (RN12) e `historico_estados` P02.
- CA4 Distância acima do raio máximo bloqueia ENTREGA.

**US-08 Kanban de pedidos.** Como Cozinha/Gestor, quero ver os pedidos por status em tempo real, para organizar a operação.
- CA1 Pedido novo aparece sem recarregar (Realtime) com alerta sonoro.

## Fase 2 — Bot, estoque, produção, recebimento e entrega

**US-09 Homologação de colaborador no bot.** Como colaborador, quero vincular meu Telegram compartilhando o contato, para acessar meu menu.
- CA1 Contato de outra pessoa (`user_id ≠ from.id`) é recusado.
- CA2 Telefone inexistente ou colaborador INATIVO → mensagem T3, nada gravado.
- CA3 Sucesso grava `telegram_chat_id` e mostra o menu da função.

**US-10 Cadastro do cliente pelo bot (T01–T11).** Como cliente, quero me cadastrar pelo Telegram (direto ou vindo do site), para fazer pedidos.
- CA1 Todas as transições T01–T11 gravam `historico_estados` conforme RN-HE01…08.
- CA2 Telefone repetido no formulário web → 409 genérico + `sucesso=false` (T09); 5 falhas → bloqueado (T10).
- CA3 Lead web expira em 24h (T08, job).
- CA4 Endereço ambíguo → pede o pin de localização.
- CA5 Aceite dos termos é obrigatório para T05.

**US-11 Pedido pelo bot.** Como cliente, quero montar o carrinho, escolher pagamento e confirmar, para comprar em poucos toques.
- CA1 Carrinho só em `sessoes_bot` até confirmar; preço congelado no P02.
- CA2 Fora do horário ou em manutenção: mensagem configurada e sem pedido.
- CA3 "Faturado" só aparece para cliente com perfil faturado.

**US-12 Pedido pelo vendedor.** Como vendedor, quero iniciar cadastro e registrar pedidos para clientes pelo bot.
- CA1 O vendedor não homologa o Telegram do cliente; o cliente conclui com o próprio número.
- CA2 Pedido com `colaborador_id` do vendedor.

**US-13 Cobrança PIX e comprovante (RN22.2, RN23).** Como cliente, quero receber o QR com o valor e mandar o comprovante, para pagar rápido.
- CA1 BR Code válido (CRC16 correto) com chave, nome, cidade e valor.
- CA2 Comprovante vai para o bucket privado e muda o status para AGUARDANDO_CONFERENCIA.
- CA3 Master aprova → PAGO, extrato (RN14), P04; recusa → PENDENTE e o cliente é avisado.

**US-14 Entrada de nota fiscal (RN05, RN13).** Como Gestor, quero lançar compras, para atualizar estoque, custo e contas a pagar.
- CA1 Lote com custo congelado; estoque somado; conta a pagar criada; tudo ou nada.
- CA2 Gestor não altera nota consolidada.

**US-15 Baixas (RN06).** Como Cozinha/Gestor, quero lançar perdas, para o estoque bater.
- CA1 Consome lotes por PEPS (ou o lote indicado em VENCIMENTO); custo não muda.

**US-16 Ficha técnica e custo (RN04).** Como Gestor, quero cadastrar receitas, para saber o custo real.
- CA1 Só insumos COMPRADO; custo recalcula quando entra lote novo de um insumo.

**US-17 OP antecipada (RN07).** Como Cozinha/Gestor, quero produzir para estoque, para atender pedidos mais rápido.
- CA1 Simulação mostra lotes e custo; conclusão consome PEPS e registra `insumos_consumidos_producao`.
- CA2 Falta de insumo → rollback com a lista do que falta.
- CA3 Duas OPs simultâneas não consomem o mesmo saldo (teste de concorrência).

**US-18 Iniciar produção do pedido (RN10).** Como Cozinha, quero iniciar a produção, para que o estoque seja baixado no momento certo.
- CA1 Bloqueia sem pagamento (exceto pago na entrega e faturado aprovado).
- CA2 Revenda: baixa direta + PEPS. Manufaturado: estoque pronto primeiro, depois OP automática com PEPS.
- CA3 Qualquer falta desfaz tudo, inclusive o status.

**US-19 Despacho e CSP (RN11.2).** Como Cozinha, quero despachar, para que o cliente receba o código e o entregador a corrida.
- CA1 CSP `^[A-Z][0-9]{3}$`; mensagem ao cliente com tempo estimado.
- CA2 Entregadores ativos (ou o escolhido) recebem o card sem valores.

**US-20 Entrega pelo bot.** Como entregador, quero aceitar, ir ao cliente e confirmar com o código, para fechar a entrega com prova.
- CA1 Primeiro aceite trava; o segundo recebe "já aceita".
- CA2 CSP errado não conclui; 3 erros alertam o operador.
- CA3 Concluir: pedido `concluido`, pagamento na entrega → PAGO, `log_entregas` com distância estática.
- CA4 Estornar exige motivo: pedido `retido_logistica` + alerta vermelho no painel.

**US-21 Cancelamento (RN11, RN11.1).** Como Master/Cozinha, quero cancelar pedidos, com estorno automático.
- CA1 Cozinha só até `em_producao`; depois, só Master com reautenticação.
- CA2 Recebimento CANCELADO/ESTORNADO + contra-lançamento; estoque devolvido conforme a regra; tudo ou nada.

**US-22 Logs e histórico.** Como Master, quero auditar tudo, para rastrear qualquer problema.
- CA1 UPDATE/DELETE em tabelas append-only falha no banco (teste de integração).

## Fase 3 — Financeiro completo, frota, hodômetro, BI e PIX automático

**US-23 Financeiro.** Como Master, quero extrato, contas a receber e a pagar, despesas manuais e saldo por período.
- CA1 Liquidação gera exatamente uma linha no extrato (RN14).
- CA2 Exportação CSV.

**US-24 Frota (RN15, RN16).** Como Gestor, quero cadastrar veículos e gastos e ver o Cep, para decidir sobre a terceirização.
- CA1 Gasto cria conta a pagar na mesma transação.
- CA2 Cep > teto mostra o alerta.

**US-25 Hodômetro (Mini App).** Como entregador, quero registrar viagens pelo Telegram, para o km do veículo se atualizar sozinho.
- CA1 `initData` inválido → 401.
- CA2 Pontos com precisão > limite descartados; distância por Haversine no servidor.
- CA3 Painel mostra a posição atual e o status (< 5 min, > 10 min).

**US-26 Relatórios.** Como Master/Gestor, quero conversão de leads, funil de abandono, fraude, tempo por status e desempenho de entregadores (RN-HE10–12).

**US-27 Mercado Pago (RN21, RN22).** Como cliente, quero pagar PIX e ter o pedido liberado sozinho.
- CA1 Webhook com assinatura válida e idempotente.

## Requisitos não funcionais
- **Desempenho:** webhook responde em < 1 s (p95); painel carrega em < 2 s em 4G.
- **Disponibilidade:** produção sem "sono" (Render Starter).
- **Precisão:** nenhum `float` em dinheiro/quantidade (teste estático).
- **Acessibilidade:** painel WCAG 2.2 AA (contraste, teclado, foco visível); KDS legível a 2 m.
- **Idioma e formato:** PT-BR, RN17.
- **Testes:** toda RN com teste unitário; fluxos ⚛ com teste de integração; CI verde para fazer merge.
