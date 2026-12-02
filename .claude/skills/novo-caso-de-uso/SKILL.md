---
name: novo-caso-de-uso
description: Cria um caso de uso do WB Delivery ponta a ponta (domínio → application → infrastructure → api/bot → testes), respeitando a Clean Architecture e a RN correspondente. Use ao implementar qualquer regra RN, transição de máquina de estado ou ação de tela/bot.
---

# Novo caso de uso

Argumento: o que fazer, ex. `orders start_production (RN10, P05/P05b)`.

1. **Entender.** Leia a RN em `docs/dominio/regras-de-negocio.md`, a transição em `docs/dominio/maquinas-de-estado.md`, a permissão em `docs/dominio/perfis-e-permissoes.md` e o critério de aceite em `docs/requisitos.md`. Se algo não estiver coberto, pare e peça ao `modelador-dominio` uma decisão nova (Dxx).
2. **Testes primeiro** (agente `escritor-testes`): `tests/unit/<contexto>/test_<caso>.py` com um teste por critério de aceite + "perfil sem permissão recebe erro". Rode e veja falhar.
3. **Domínio** (`contexts/<ctx>/domain/`): métodos do agregado, VOs, eventos, erros de domínio (`DomainError` com código, ex. `PAGAMENTO_PENDENTE`). Sem framework.
4. **Application** (`contexts/<ctx>/application/<caso>.py`): função/classe que recebe `Actor` + DTO, faz `Policy.require`, abre a Unit of Work, carrega pelos ports, chama o domínio, salva, grava `historico_estados` e outbox, faz commit. Chamadas a outros contextos só pela `application` deles, passando a mesma UoW quando ⚛.
5. **Infrastructure:** repositório SQL (SQLAlchemy Core), com `FOR UPDATE` onde houver disputa. Teste de integração se for ⚛.
6. **Entrada:** rota em `contexts/<ctx>/api/` (schema de entrada e saída por perfil) e/ou handler em `bot/`. Fina: valida, monta `Actor`, chama o caso, traduz erro para HTTP/mensagem.
7. **Verificar:** `just check`. Depois, agente `revisor-arquitetura` (e `revisor-seguranca` se tocar auth/dinheiro/dados pessoais).
8. **Registrar:** marque a tarefa em `docs/roadmap.md`.
