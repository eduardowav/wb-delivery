# ADR 0005 — Hodômetro GPS como Telegram Mini App dentro do contexto Frota

- **Status:** aceito
- **Data:** 2026-12-02

## Contexto
O hodômetro nasceu como projeto paralelo em Apps Script: Web App aberto no Chrome do celular, `watchPosition`, filtros (precisão ≤ 20 m, deslocamento ≥ 15 m), captura a cada 30 s, abas Viagens/Veiculos/Tracker/EstadoAtual e um dashboard com mapa. No WB Delivery ele alimenta a frota: `odometro_atual`, Cep (RN16), R$/km, km/L e o "custo operacional em tempo real". Regra de canal: **entregador só usa o bot**.

## Decisão
- O hodômetro vira o submódulo `fleet.odometer` (tabelas `frota_viagens`, `frota_rastreio`, `frota_posicao_atual`; parâmetros em `configuracoes_sistema`).
- Interface: **Telegram Mini App** em `/mini/hodometro` (mesma SPA do painel), aberto pelo botão `🧭 Hodômetro` do bot. Usa o `LocationManager` do Mini App (Bot API 8.0+, [doc](https://core.telegram.org/bots/webapps)) com fallback para `navigator.geolocation`. Autenticação pelo `initData` assinado (HMAC com o token do bot), sem senha.
- Pipeline herdado do protótipo: ponto a cada 30 s → descarta ruim → posição atual imediata → lote para o rastreio a cada 2–5 min e no fim (IndexedDB segura o que não foi enviado offline) → distância por Haversine no servidor.
- Implementação na **Fase 3** do roadmap.

## Alternativas
- **PWA separado:** GPS em segundo plano um pouco melhor, mas quebra a regra "entregador só no bot" e exige outro login.
- **Localização ao vivo do Telegram:** zero tela nova, mas sem controle de viagem/odômetro e com frequência imprevisível. Fica como plano B ou complemento.

## Consequências
- ➕ Entregador não sai do Telegram; login automático; reaproveita a lógica já validada no protótipo com dados reais.
- ➖ O Mini App precisa ficar aberto em primeiro plano (o mesmo limite do Web App original). Orientação: celular no suporte, tela ligada, carregando.
- ➖ Trajetos são dados pessoais do entregador: retenção de 90 dias dos pontos brutos e aviso de rastreamento só durante a viagem ([seguranca.md](../seguranca.md)).
