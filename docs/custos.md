# Custos mensais estimados

Preços e limites pesquisados em dez/2026. **Mudam com frequência:** confira antes de assinar.

| Serviço | Uso | Plano grátis (limites) | Quando pagar | Custo pago |
|---|---|---|---|---|
| Supabase | Postgres, Auth, Realtime, Storage | 2 projetos ativos, 500 MB de banco, 1 GB de storage, 5 GB de egress; **pausa após ~7 dias sem atividade; sem backup diário** ([pricing](https://supabase.com/pricing)) | produção com operação real (backup diário, sem pausa) | Pro **US$ 25/mês** (8 GB inclusos) |
| Render | API FastAPI + bot + worker | Web Service grátis **dorme após 15 min** sem tráfego e leva ~1 min para acordar; 750 h/mês ([docs](https://render.com/docs/free)) | produção: o webhook do Telegram não pode esperar 1 min | Starter **~US$ 7/mês** |
| Cloudflare Pages | painel, `/cadastro`, Mini App | builds e banda generosos no grátis | — | US$ 0 |
| Telegram Bot API | bot e Mini App | grátis | — | US$ 0 |
| Geoapify | geocodificação | 3.000 consultas/dia ([pricing](https://geoapify.com/pricing)) | > 3.000/dia (improvável) | a partir de ~€ 50/mês |
| BrasilAPI / ViaCEP | CEP | grátis | — | US$ 0 |
| Tiles OSM / Leaflet | mapas do painel | uso leve com atribuição | volume alto → MapTiler/Stadia | — |
| Mercado Pago (Fase 3) | PIX dinâmico | sem mensalidade | por transação | taxa por PIX recebido (consultar) |
| Domínio `.com.br` | painel e API | — | — | ~R$ 40/ano |
| GitHub | repositório + Actions | público: Actions grátis | — | US$ 0 |

## Cenários

| Cenário | Mensal |
|---|---|
| Desenvolvimento e testes | **R$ 0** (tudo no grátis; bot de teste por polling local) |
| Piloto (operação pequena) | **~US$ 7** (Render Starter) + domínio; Supabase grátis, aceitando o risco de não ter backup diário (fazer `pg_dump` semanal pelo GitHub Actions) |
| Produção real | **~US$ 32** (Render Starter + Supabase Pro) + domínio ≈ **R$ 180–200/mês** no câmbio atual |

## O que muda com o crescimento
- Rastreio GPS é o que mais cresce: ~2 pontos/min por entregador em rota → retenção de 90 dias e resumo por viagem mantêm o banco abaixo de 500 MB por bastante tempo.
- Comprovantes (imagens): comprimir para ~200 KB no upload; 1 GB comporta ~5.000.
- Mais de uma instância da API exige mover o worker da outbox para um *Background Worker* separado no Render (~US$ 7).
