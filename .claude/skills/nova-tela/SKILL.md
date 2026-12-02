---
name: nova-tela
description: Cria uma tela do painel, do /cadastro ou do Mini App do WB Delivery com o fluxo Impeccable (shape → craft → audit/polish) e motion do Emil Kowalski. Use ao começar qualquer tela nova ou refazer uma existente.
---

# Nova tela

Argumento: a tela, ex. `kanban de pedidos`.

1. Leia a seção da tela em `docs/fluxos/painel-web.md`, os perfis que a acessam em `docs/dominio/perfis-e-permissoes.md`, `PRODUCT.md` e `DESIGN.md`.
2. `/impeccable shape <tela>`: tarefa do usuário, hierarquia (estado primeiro), dados, ações por perfil, estados.
3. Confirme que os endpoints existem. Se não, crie primeiro com a skill `novo-caso-de-uso`.
4. Construa (agente `designer-ui`) em `frontend/src/features/<feature>/` com `components/ui` e tokens de `frontend/src/design/`. Use TanStack Query para dados e o Realtime do Supabase se a tela for ao vivo.
5. Estados: vazio, carregando, erro, sem permissão.
6. Motion com `emil-design-eng`: entrada de item novo, drawer, toasts; tokens de duração/easing; `prefers-reduced-motion`.
7. `/impeccable audit` + `/impeccable polish`; depois o agente `revisor-ux`.
8. Rode o app e olhe a tela nas larguras reais (1280 e 390; KDS em 1920).
9. Marque no `docs/roadmap.md`. Depois das primeiras telas, rode `/impeccable document` (merge) para atualizar o DESIGN.md.
