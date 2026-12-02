# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack
React + Vite + TypeScript + Tailwind (SPA no Cloudflare Pages) consumindo uma API FastAPI; Supabase (Auth, Realtime, Storage). Inclui um Telegram Mini App (hodômetro) servido pela mesma SPA. O canal principal dos clientes, vendedores e entregadores é o **bot do Telegram** (texto e botões inline), não a web.

## Users
- **Master (dono)** e **Gestor** — operam a retaguarda no computador e às vezes no celular: triagem de pedidos, estoque, produção, cadastros, frota e (Master) financeiro.
- **Cozinha** — tela fixa na cozinha (KDS) e computador do balcão; mãos ocupadas, leitura a distância, pressa no horário de pico.
- **Visitante/lead** — chega pelo link ou QR e preenche nome, e-mail e telefone para cair no bot.
- **Entregador** — só usa o Mini App do hodômetro dentro do Telegram, com o celular no suporte da moto.
- Clientes PF/PJ, vendedores e entregadores usam o **bot**; não veem o painel.

## Product Purpose
Gerir uma operação de salgados e revenda com delivery, do pedido no Telegram à entrega confirmada por código, com estoque (PEPS), custo de produção, cobrança PIX e caixa se atualizando sozinhos. Sucesso: pedidos fluindo sem planilha, zero entrega sem comprovação, estoque batendo e decisão de frota baseada em custo por entrega.

## Positioning
Retaguarda que conversa com um bot de Telegram que o cliente já usa, sobre um backend com regras de negócio reais (preço congelado, trava financeira, PEPS, estorno em cascata, log imutável). Não é um "cardápio digital": é a operação inteira, da compra de insumo ao livro-caixa.

## Operating Context
- Pico de pedidos com várias pessoas olhando o mesmo Kanban; alerta sonoro quando um pedido entra.
- KDS numa tela da cozinha, lido a cerca de 2 m, com toque ou mouse.
- Conferência de comprovante PIX (imagem ao lado dos dados do pedido).
- Lançamento de nota fiscal com balança e caixa de insumos na mão.
- Belém/PA: conexão móvel instável; formato brasileiro (DD/MM/AAAA, R$ 1.250,50); fuso America/Belem.

## Capabilities and Constraints
- Perfis com painel: MASTER, GESTOR, COZINHA (escopo `web_panel`). Menu e campos variam por perfil; custos e margens nunca aparecem para Cozinha.
- Atualização ao vivo (Realtime) no Kanban, KDS e expedição.
- Formulário público `/cadastro` (3 campos + QR do bot) com captcha.
- Mini App do hodômetro: iniciar/finalizar viagem, km, status do GPS; precisa ficar aberto.
- Termos: pedido, OP, CSP (código de 4 caracteres, ex. A123), lote, PEPS, ficha técnica, estorno, retido na logística. Glossário em `docs/dominio/glossario.md`.
- Indefinido: logo e nome final de domínio.

## Brand Commitments
Nome: **WB Delivery**. Voz em português do Brasil, direta e cordial, sem jargão técnico para o cliente ("Seu pedido está a caminho"). Não existe logo ainda; usar wordmark textual até haver um.

## Evidence on Hand
- Especificação completa e decisões: `docs/`.
- Mockups de texto do bot e do painel na doc original (`docs/referencias/legado/`, fora do git).
- Não existem fotos de produtos, depoimentos nem métricas reais: não inventar.

## Product Principles
1. **Estado primeiro.** Toda tela responde "em que pé está?" antes de qualquer outra coisa.
2. **Ninguém digita o que o sistema sabe.** Preço, custo, frete, CSP e datas vêm do sistema.
3. **Erro cedo e claro.** Bloquear com a razão ("pagamento pendente", "falta 2 kg de frango") em vez de falhar silencioso.
4. **O mesmo número em todo lugar.** Bot, painel e relatório mostram os mesmos valores (uma fonte de verdade).
5. **Cozinha não lê, bate o olho.** Telas de operação são para relance.

## Accessibility & Inclusion
WCAG 2.2 AA no painel: contraste, navegação por teclado, foco visível, sem depender só de cor para status (cor + ícone + texto). KDS com tipografia grande. `prefers-reduced-motion` respeitado. Alertas sonoros também visuais.
