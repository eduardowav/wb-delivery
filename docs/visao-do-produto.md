# Visão do produto — WB Delivery

## Problema
Uma operação de salgados e produtos de revenda (Belém/PA) vende para consumidores e empresas, fabrica na própria cozinha e entrega com frota própria. Hoje a gestão está espalhada: planilhas, mensagens e um protótipo em Apps Script que não aguenta transação, concorrência nem auditoria. As consequências: o custo real de cada coxinha é desconhecido, o estoque não bate (óleo, gás e perdas), pedido pago e pedido produzido se confundem, não há prova de entrega e não se sabe se a frota própria compensa.

## Para quem

| Público | O que ganha |
|---|---|
| Dono (Master) | custo, margem, caixa e decisão de frota com números |
| Gestor e cozinha | fila de pedidos clara, produção com baixa automática, alerta de estoque |
| Vendedor | registrar cliente e pedido pelo Telegram, na rua |
| Entregador | corrida, rota e confirmação no Telegram, sem app novo |
| Cliente PF/PJ | pedir pelo Telegram em segundos, pagar com PIX, acompanhar e receber com código de segurança |

## Proposta de valor
**Do pedido no Telegram à entrega com código de segurança, com estoque, custo e caixa se atualizando sozinhos.** Um bot que o cliente e a equipe já sabem usar, na frente de um backend com regras de negócio de verdade (PEPS, preço congelado, trava financeira, estorno em cascata).

## Escopo do MVP (Fases 1 e 2 do roadmap)
Cadastros (equipe, clientes, fornecedores, produtos, ficha técnica, preço) · pedido pelo painel e pelo bot · frete por distância · PIX com BR Code e comprovante · trava financeira e produção (OP automática, PEPS) · despacho com CSP · entrega pelo bot · recebimento e contas a pagar automáticos · logs e histórico de estados.

## Depois do MVP (Fase 3)
Financeiro completo (extrato, despesas, saldo), frota e Cep, hodômetro (Mini App), relatórios de BI, Mercado Pago (PIX dinâmico e conciliação). Ideias futuras em [pos-mvp.md](pos-mvp.md).

## Fora do escopo
Emissão de nota fiscal, app nativo, WhatsApp como canal, marketplace (iFood etc.), roteirização de múltiplas entregas, multiempresa.

## Métricas de sucesso (3 meses após o lançamento)
- ≥ 70% dos pedidos entrando pelo bot.
- 100% das entregas concluídas com CSP (zero "entreguei sem comprovar").
- Diferença de estoque físico × sistema < 5% nos insumos principais.
- Tempo de confirmação de PIX (comprovante → aprovado) < 10 min no horário de operação.
- Relatório Cep mensal usado para decidir frota própria × terceirizada.
- Conversão lead → cliente ativo ≥ 60% (RN-HE10).
