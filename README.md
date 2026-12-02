# WB Delivery

**Do pedido no Telegram à entrega com código de segurança, com estoque, custo e caixa se atualizando sozinhos.**

> 🚧 **Status:** documentação completa; código começa na Fase 1 do [roadmap](docs/roadmap.md). Este repositório é o recomeço de um protótipo em Google Sheets + Apps Script.

<!-- Print/GIF do painel e do bot entram aqui quando existirem -->

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Supabase-4169E1?logo=postgresql&logoColor=white)
![React](https://img.shields.io/badge/React-TypeScript-61DAFB?logo=react&logoColor=black)
![Telegram](https://img.shields.io/badge/Telegram-Bot%20%2B%20Mini%20App-26A5E4?logo=telegram&logoColor=white)

## O que faz
- **Cliente (PF ou PJ)** se cadastra e compra pelo **bot do Telegram**: catálogo, carrinho, frete por distância, PIX com QR e envio do comprovante.
- **Cozinha** vê os pedidos ao vivo num Kanban; ao iniciar a produção, o sistema confere o pagamento e baixa o estoque por **PEPS** (lote mais antigo primeiro), fabricando o que faltar por ficha técnica.
- **Expedição** despacha: o cliente recebe um **código de segurança** (ex.: `A123`) e os entregadores recebem a corrida no Telegram. Só conclui com o código certo.
- **Financeiro** se escreve sozinho: cobrança ao confirmar o pedido, conta a pagar ao lançar nota, livro-caixa imutável.
- **Frota** com custo por entrega e um **hodômetro GPS** em Telegram Mini App.

## Destaques técnicos
- **Clean Architecture + DDD** em monólito modular: 10 bounded contexts, domínio em Python puro testável ([ADR 0001](docs/adr/0001-arquitetura.md)).
- **Regras atômicas de verdade:** cada caso de uso em uma transação Postgres; `SELECT … FOR UPDATE` no PEPS; "primeiro aceite vence" na corrida.
- **Defesa em profundidade:** regra no domínio + constraints, triggers append-only e RLS no banco ([ADR 0003](docs/adr/0003-regras-em-python.md)).
- **Outbox transacional** para mensagens do Telegram: nada se perde se a API cair.
- **Duas máquinas de estado auditadas** (cadastro T01–T11, pedido P01–P08) com histórico imutável e métricas de funil.
- Geocodificação escolhida pelos **termos de uso**, não só pelo preço ([ADR 0004](docs/adr/0004-geocodificacao.md)).

## Stack
Python 3.12 · FastAPI · aiogram 3 · SQLAlchemy Core + asyncpg · PostgreSQL no Supabase (RLS, Realtime, Storage, pg_cron) · React + Vite + TypeScript + Tailwind · Render · Cloudflare Pages · GitHub Actions. Detalhes em [ADR 0002](docs/adr/0002-stack.md).

## Documentação
| | |
|---|---|
| [Visão do produto](docs/visao-do-produto.md) | problema, público, escopo, métricas |
| [Requisitos](docs/requisitos.md) | histórias com critérios de aceite |
| [Arquitetura](docs/arquitetura.md) | C4, pastas, regra de dependência, transações |
| [Domínio](docs/dominio/) | dicionário de dados, regras RN, máquinas de estado, perfis, glossário |
| [Fluxos](docs/fluxos/) | bot, painel, processos ponta a ponta |
| [Decisões de consolidação](docs/decisoes-de-consolidacao.md) | como as contradições da especificação original foram resolvidas |
| [ADRs](docs/adr/) | decisões de arquitetura |
| [Segurança e LGPD](docs/seguranca.md) · [Custos](docs/custos.md) · [Roadmap](docs/roadmap.md) · [Pós-MVP](docs/pos-mvp.md) | |

## Como rodar
_A partir da Fase 1._ O plano:
```bash
just dev      # Supabase local + API (uvicorn) + bot (polling) + frontend (vite)
just test     # pytest + vitest
just check    # lint + tipos + testes (o mesmo do CI)
```

## Estrutura (alvo)
```
backend/src/wb/{shared_kernel,platform,contexts/<contexto>/{domain,application,infrastructure,api},bot,workers}
frontend/src/{app,features,components/ui,design,lib}
supabase/{migrations,seed.sql}
docs/
```

## Autor
Eduardo Braga — desenvolvedor backend (Python).
