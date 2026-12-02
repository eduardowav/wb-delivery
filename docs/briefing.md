# Briefing — WB Delivery (recomeço 2026)

> Registro de **por que o projeto é assim**. Kickoff em 2026-12-02, com plano aprovado pelo Eduardo na mesma sessão.

## Pedido original

> "Vamos recomeçar o projeto WB Delivery do zero. Deveremos de início reescrever toda a documentação utilizando tecnologias melhores: banco de dados ao invés de planilhas, deploy ao invés de Apps Script. A única coisa que manteremos é o uso do Telegram. Hoje o dia é somente para terminarmos a documentação completa; não deve alterar nada o esquema do projeto, apenas as tecnologias utilizadas."

Interpretação aplicada: **o domínio não muda**. Continuam as mesmas tabelas, perfis, regras de negócio (RN01–RN23, RN-HE01–RN-HE12), máquinas de estado e fluxos. Trocam-se as tecnologias (Google Sheets → PostgreSQL, Apps Script → API Python com deploy) e documentam-se as **contradições internas** da documentação original, com a versão escolhida para cada uma ([decisoes-de-consolidacao.md](decisoes-de-consolidacao.md)).

## Arquivos de apoio

Todos foram abertos e lidos (não foram julgados pelo nome). Estão em `docs/referencias/legado/`, **fora do git**.

| Arquivo (nome novo) | Nome original | O que é |
|---|---|---|
| `documentacao-deliveryapp-v1.1.pdf` | Documentação Sistema DeliveryApp - v1.1.pdf | Especificação mestre, 228 páginas: 26 tabelas, RNs, perfis, máquinas de estado, fluxos, mockups do bot e do painel e esboços de código Apps Script. Fonte principal. |
| `mapa-modulos-formularios-scripts-v1.2.pdf` | DeliveryApp_Mapa_Completo_Modulos-md.pdf | Guia de implementação (v1.2): módulos, funções, formulários, matriz de permissões, canais por perfil e ordem de implementação em 3 fases. |
| `integracao-inicial-bot-telegram-CONTEM-TOKEN.docx` | Integração Inicial WBD- Bot Telegram.docx | Primeira conversa sobre registrar pedidos via Telegram (planilha "Controle de Pedidos"). **Contém o token real do bot e a URL do Web App** e por isso nunca pode ser publicado. |
| `roteiro-basico-criacao-bots.docx` | 📋 ROTEIRO BÁSICO CRIAÇÃO BOTs_.docx | Checklist genérico para especificar bots (abas, perfis, fluxo, menus, integrações). |
| `hodometro/hodometro-gps-ideia-inicial.docx` | Hodômetro baseado no GPS.docx | Ideia e código do hodômetro: Web App, `watchPosition`, Haversine e filtros de ruído (precisão > 20 m, deslocamento < 5 m). |
| `hodometro/hodometro-gps-app-dashboard.docx` | Hodômetro GPS APP.docx | Evolução: abas Viagens/Veiculos/Tracker/EstadoAtual, captura a cada 30 s, envio em lote, dashboard com mapa e status (ativo < 5 min, offline > 10 min). |
| `hodometro/planilha-v1/v2-viagens.xlsx` | Projeto Hodometro GPS (v2).xlsx | Versões iniciais: só a aba Viagens. |
| `hodometro/planilha-v6-*-dados-gps-reais.xlsx` | Projeto Hodometro GPS v6-1/2/3.xlsx | Versão final do modelo (Viagens, Veiculos, Tracker, EstadoAtual, Config), com cerca de 1.000 pontos GPS **reais** (placas e trajetos em Belém/PA). Dado pessoal, fora do git. |
| `der-v1.1.png` | página 53 do PDF v1.1 | Diagrama entidade-relacionamento original. |

Também foi consultado o `docs/NEW_ARCHITECTURE.md` da tentativa anterior (FastAPI + React + Supabase). Por decisão do Eduardo, tudo do projeto antigo foi descartado: código, histórico git, tarefas no Notion e a paleta verde. Vale só o que está neste repositório.

## Rodadas de perguntas e respostas

### Rodada 1 — Propósito e escopo
| Pergunta | Resposta |
|---|---|
| Pra quem é o WB Delivery? | **Negócio próprio + portfólio.** Operação real; o repositório é vitrine de backend. Sem modo freelance. |
| Qual stack substitui Sheets + Apps Script? | **Padrão do Eduardo:** FastAPI + Python 3.12 (API e bot via webhook) · React + Vite + TS + Tailwind (painel) · Supabase Postgres (RLS, Realtime, Storage, Auth) · Render + Cloudflare Pages. |
| O hodômetro GPS entra? | **Sim, como submódulo da Frota.** Documentado agora, implementado depois do MVP. |
| Onde nasce o projeto? | **Nesta pasta** (`WB Delivery - Copia`). Depois o Eduardo pediu para descartar o histórico do código antigo: o repositório começa no commit de documentação. |

### Rodada 2 — Usuários e funcionalidades
| Pergunta | Resposta |
|---|---|
| Qual tabela de canais por perfil é oficial? | **Mapa v1.2**: Master web+bot · Gestor web+bot · Cozinha só web · Vendedor só bot · Ajudante nenhum · Entregador só bot · Clientes só bot · Lead só formulário web. |
| Quem são os clientes? | **PF e PJ no mesmo fluxo.** PJ pode ter perfil comercial "faturado" definido pelo Gestor/Master. |
| Como o entregador usa o hodômetro sem sair do Telegram? | **Telegram Mini App** (página web aberta dentro do bot, GPS do celular, login automático pelo Telegram). |
| Ordem do MVP | **As 3 fases do Mapa v1.2.** |

### Rodada 3 — Domínio (contradições, parte 1)
| Pergunta | Resposta |
|---|---|
| Status oficial do pedido | **Máquina P01–P08 + `pronto_para_entrega` e `retido_logistica`** (ambos já existiam nos fluxos do painel e de entrega). |
| CSP | **RN11.2: uma letra + 3 dígitos (ex.: A123), gerado ao despachar.** |
| Momento da baixa de estoque do pedido | **RN10: na transição para `em_producao`.** |
| Homologação do colaborador no bot | **Só contato nativo** (botão "Compartilhar meu número"; `contact.user_id == from.id`; telefone bate com o cadastro). O pedido dos 4 dígitos do CPF foi descartado. |

### Rodada 4 — Domínio (contradições, parte 2)
| Pergunta | Resposta |
|---|---|
| Permissões do Gestor | **Matriz do Mapa v1.2** (Gestor opera quase tudo; sem financeiro, sem alterar configurações, sem exclusão física, sem criar Master/Gestor). |
| Existe perfil FINANCEIRO? | **Não.** Onde a doc diz FINANCEIRO, entende-se MASTER. Fica no pós-MVP. |
| Tipo de produto | **2 tipos da tabela: `COMPRADO` e `MANUFATURADO`**, com a flag `vendavel` separando insumo de revenda. "REVENDA" na RN10 = `COMPRADO` + `vendavel = true`. |
| Pagamento faturado (B2B) e trava RN10 | **Faturado libera a produção se o cliente estiver aprovado** (perfil comercial definido por Gestor/Master). |
| Conflito OP × RN10 (manufaturado) | **Sob encomenda + estoque pronto.** Na RN10, o sistema baixa primeiro o produto pronto (vindo de OP antecipada); o que faltar vira OP automática vinculada ao pedido, que baixa insumos por PEPS. |

### Rodada 5 — Técnica e integrações
| Pergunta | Resposta |
|---|---|
| Onde ficam as regras de negócio | **Domínio em Python + transação Postgres.** O banco garante as invariantes duras (UNIQUE, CHECK, FK, append-only por trigger). |
| Geocodificação e tempo estimado | "Não sei qual o melhor e mais fácil, sem erro e grátis no começo; escolha você." Decisão: **CEP (BrasilAPI/ViaCEP) → Geoapify (OSM) → pin de localização do Telegram**, com tempo estimado por fórmula. Ver [ADR 0004](adr/0004-geocodificacao.md). |
| PIX | **BR Code estático agora (RN22.2) e Mercado Pago na Fase 3 (RN21/RN22).** |
| Login do painel | **Os dois:** Supabase Auth e-mail+senha e botão opcional "Entrar com Telegram". |

### Rodada 6 — Design
| Pergunta | Resposta |
|---|---|
| Identidade visual | **Criar agora** no `DESIGN.md` (logo pendente). |
| Vibe do painel | **Ferramenta densa e clara** (estilo Linear/Stripe; cor só para estado; KDS com fonte grande). |
| Motion | **Sutil** (princípios do Emil Kowalski; `prefers-reduced-motion`). |
| Onde nascem as telas | **Direto no código com Impeccable.** |

### Rodada 7 — Entrega, qualidade e vitrine
| Pergunta | Resposta |
|---|---|
| Deploy | **Render (API + webhook) + Cloudflare Pages (painel, lead, Mini App) + Supabase.** Ambientes de teste e produção. |
| Rigor | **Testes nas regras + CI** (unitários para cada RN, integração da API, GitHub Actions). |
| GitHub | **Público, de portfólio.** Originais, token e GPS real ficam fora. Criação só com "sim". |
| O que praticar | Clean Architecture + DDD · Bots e máquinas de estado · Postgres a fundo. |

### Rodada final
| Pergunta | Resposta |
|---|---|
| Além de `docs/`, criar a infra do Claude? | **Sim:** docs + CLAUDE.md + `.claude/` (agentes, skills, hooks). Nenhum código do sistema hoje. |
| Sobrou algo? | "Tudo isso que tem na pergunta (impressora térmica, WhatsApp, cardápio por categorias, horário de funcionamento, valor por corrida, nota fiscal) vai vir depois; anota em um documento do que fazer depois do MVP." Ver [pos-mvp.md](pos-mvp.md). |

## Alerta registrado no kickoff

O token do bot de teste (@wbdeliverytest_bot) estava em texto puro no docx legado. **Resolvido:** o Eduardo revogou no @BotFather em 2026-12-02; o token novo fica só em variável de ambiente.
