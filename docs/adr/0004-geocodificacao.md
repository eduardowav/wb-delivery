# ADR 0004 — Geocodificação e tempo estimado: CEP → Geoapify → pin do Telegram; tempo por fórmula

- **Status:** aceito (com pendência de verificação, abaixo)
- **Data:** 2026-12-02

## Contexto
A RN19 exige lat/long de clientes, fornecedores e sede, **gravadas para sempre** (inclusive cópia estática no pedido e no `log_entregas`). A RN20 calcula o frete por Haversine e a RN11.2 informa ao cliente o tempo estimado. Pedido do Eduardo: "o mais fácil de implementar, sem erro e gratuito no começo".

Pesquisa (dez/2026):
- **Google Geocoding**: ótima precisão e cota grátis de 10 mil/mês ([preços](https://developers.google.com/maps/billing-and-pricing/pricing-categories)), mas os termos permitem guardar lat/long **por no máximo 30 dias** ([termos](https://cloud.google.com/maps-platform/terms/maps-service-terms)). Isso é incompatível com a RN19.
- **Geoapify** (dados OpenStreetMap): plano grátis de 3.000 consultas/dia, uso comercial no plano grátis, exige atribuição ([preços](https://geoapify.com/pricing)).
- **Nominatim público**: 1 req/s e política de uso restritiva; serve como plano B de baixo volume.
- **Telegram**: o usuário pode mandar a **localização nativa** (pin), que é exata e não custa nada.

## Decisão
Porta `Geocoder` no `platform`, com a cadeia:
1. **CEP → BrasilAPI (fallback ViaCEP)**: padroniza logradouro, bairro, cidade e UF (grátis, sem chave).
2. **Geoapify** geocodifica "logradouro, número, bairro, cidade, UF, Brasil", filtrando `countrycode=br`. Aceita só resultado com confiança ≥ 0,8 e tipo `building`/`street`; senão é "ambíguo".
3. **Ambíguo:** no bot, `[📍 Enviar minha localização]`; no painel, mapa (Leaflet + tiles OSM) com pino arrastável. Grava `origem_coordenada`.
4. Resultados guardados para sempre na própria linha (cliente/fornecedor/sede/pedido).

**Tempo estimado (RN11.2), sem API paga:**
```
tempo_min = tempo_medio_preparo_min (só se ainda não saiu)
          + (distancia_haversine_km × fator_rota ÷ velocidade_media_kmh) × 60
```
`fator_rota` (padrão 1,30) e `velocidade_media_kmh` (padrão 25) ficam em `configuracoes_sistema` e podem ser calibrados com as viagens reais do hodômetro.

## Consequências
- ➕ R$ 0 no começo; nenhuma cláusula impede guardar coordenadas; o pin do Telegram elimina o caso difícil (endereço que o geocoder não acha).
- ➖ OSM em bairros periféricos pode ser menos preciso que o Google; mitigado pelo pin e pelo mapa arrastável.
- ➖ O tempo estimado é aproximado. Se for importante, trocar por OSRM/OpenRouteService no adaptador.

## Pendência
- [ ] Confirmar nos Termos da Geoapify (geoapify.com/terms) que guardar resultados permanentemente é permitido no plano grátis. Se não for, trocar o passo 2 por LocationIQ ou Nominatim auto-hospedado; o resto não muda.
