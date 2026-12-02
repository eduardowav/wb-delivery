# O que fazer depois do MVP

Ideias levantadas no kickoff e na documentação original que **não entram no MVP**. Viram tarefas quando o MVP (Fases 1–2) estiver em produção. Cada item diz de onde veio.

## Pedidos do Eduardo (kickoff 2026-12-02)

| # | Item | Notas para quando for fazer |
|---|---|---|
| PM-01 | **Impressora térmica** na cozinha | A doc imagina: "a impressora solta a ficha da coxinha" quando o pedido vai para produção. Opções: impressora ESC/POS em rede + agente local que lê a outbox, ou impressão pelo navegador do KDS. |
| PM-02 | **WhatsApp** como canal | Hoje o pedido por WhatsApp é lançado manualmente pela Cozinha (canal PAINEL_WEB). Integração oficial: WhatsApp Cloud API (pago por conversa). O bot reaproveitaria os mesmos casos de uso; só muda o adaptador. |
| PM-03 | **Cardápio por categorias** | O menu do cliente na doc tinha "Lanches, Bebidas, Sobremesas". Nova tabela `categorias` + `produtos.categoria_id`; o bot mostra categorias antes dos produtos. |
| PM-04 | **Horário de funcionamento avançado** | O MVP tem abertura/fechamento únicos + modo manutenção. Depois: horário por dia da semana, feriados, pedido agendado para quando abrir. |
| PM-05 | **Valor por corrida do entregador** | Campo "Valor por corrida (motoboy)" do formulário de colaborador. Calcular o repasse por entrega concluída e somar ao "fechamento de entregadores" e ao custo por entrega. |
| PM-06 | **Nota fiscal** (NF-e/NFC-e) | Integração com emissor (Focus NFe, eNotas, Plug Notas). `configuracoes_sistema.cnpj_empresa` já existe. |

## Já previstos na documentação original

| # | Item | Origem |
|---|---|---|
| PM-07 | Perfil **FINANCEIRO** dedicado (painel: recebimentos, pagamentos, comprovantes, extrato) | matriz "FIN" da v1.1 ([D03](decisoes-de-consolidacao.md)) |
| PM-08 | **Permissões avançadas** por usuário (checkboxes "Permitir cadastrar produtos", "Gerenciar fila de produção") além do perfil | tela de permissões do Master (v1.1) |
| PM-09 | **Custo médio ponderado** como valor patrimonial do estoque (além do custo do último lote) | fluxo de compras, "opcional avançado" |
| PM-10 | **Relatório de reativação** (clientes sumidos) e histórico de compras por cliente | menu Cadastros > Clientes |
| PM-11 | **Ranking de entregadores** e tempo de entrega por bairro | log_entregas (foco de BI) |
| PM-12 | **"Custo operacional em tempo real"** (R$/km, consumo estimado, ranking de motoristas) | hodômetro, "ideia muito boa (diferencial)" |
| PM-13 | **Página web do pedido** para o cliente enviar comprovante sem o Telegram | RN23 ("ou pela página web do pedido") |
| PM-14 | Alertas da frota por Telegram (veículo parado/offline) | hodômetro APP |
| PM-15 | E-mail de confirmação de cadastro (Resend) | T05 `disparar_email_confirmacao()` |
| PM-16 | Validação de endereço pelos Correios | T05 `validar_endereco_servico_correios()` |
| PM-17 | Mapa com trilhas históricas e tempo parado × rodando | hodômetro APP |

## Ideias técnicas
- Roteirização de várias entregas na mesma corrida.
- Rastreio em segundo plano (app nativo leve) se o Mini App não bastar.
- Observabilidade: Sentry (erros) e métricas no Grafana.
