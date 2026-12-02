# Painel web (retaguarda) e páginas públicas

React + Vite + TS + Tailwind, hospedado no Cloudflare Pages. Fala com a API FastAPI (`/api/v1`) e recebe atualizações ao vivo pelo **Supabase Realtime**. Sem recarregar a página: novo pedido entra no Kanban com alerta sonoro, e o estorno de entrega pisca em vermelho. Design em [DESIGN.md](../../DESIGN.md).

## Aplicações frontend

| App | Rota | Quem | Auth |
|---|---|---|---|
| Painel | `/` | MASTER, GESTOR, COZINHA | Supabase Auth (e-mail+senha) ou "Entrar com Telegram"; exige escopo `web_panel` |
| Cadastro (lead) | `/cadastro` | público | nenhuma; Turnstile + rate limit |
| Mini App hodômetro | `/mini/hodometro` | ENTREGADOR (dentro do Telegram) | `initData` do Telegram validado na API |
| Pedido (página pública do pedido) | `/p/{token}` | cliente | link assinado (opcional, para enviar comprovante pela web — RN23) |

## Menu lateral por perfil

| Seção | Itens | MASTER | GESTOR | COZINHA |
|---|---|:---:|:---:|:---:|
| Operação | Dashboard · Pedidos (Kanban) · KDS · Expedição/Entregas | ✅ | ✅ | ✅ (sem dashboard financeiro) |
| Cadastros | Clientes · Colaboradores · Fornecedores | ✅ | ✅ | Clientes (RU) |
| Produtos | Produtos · Fichas técnicas · Precificação | ✅ | ✅ (sem custos) | — |
| Estoque | Entrada de NF · Baixas · Lotes · Alertas | ✅ | ✅ | Baixas |
| Produção | Ordens de produção | ✅ | ✅ | ✅ |
| Financeiro | Extrato · Recebimentos · Comprovantes · Pagamentos | ✅ | — | — |
| Frota | Veículos · Gastos · Relatório Cep · Mapa ao vivo · Viagens | ✅ | ✅ | — |
| Relatórios | Vendas · Leads/funil · Tempo por status · Entregadores | ✅ | ✅ | — |
| Sistema | Configurações · Permissões · Logs | ✅ | Logs (R) | — |

## Telas

### Dashboard
KPIs do dia: vendas, ticket médio, pedidos por status, entregas pendentes, estornos, alertas de estoque e (Master) saldo do caixa.

### Pedidos — Kanban (padrão) e tabela
- Colunas: **Pendente · Aguardando pagamento · Pago · Em produção · Pronto · Saiu para entrega · Retido** (+ Concluído/Cancelado filtráveis).
- Card: número, cliente, valor, hora, canal (🤖 bot / 🖥️ painel), **sinal da trava RN10** (🟢 liberado / 🔴 pagamento pendente), 📎 se houver comprovante a conferir.
- Clique abre o **painel lateral de rastreabilidade** (4 blocos da doc): (1) cabeçalho comercial e financeiro; (2) linha do tempo da máquina de estados; (3) itens e auditoria de manufatura (OP, lotes PEPS consumidos; revenda = "baixa direta"); (4) logística (CSP protegido, entregador, veículo, ações).
- Ações conforme o estado e o perfil: Iniciar produção · Concluir preparo · Despachar · Confirmar retirada · Cancelar (Master após `pronto`, com reautenticação).
- **Novo pedido manual:** cliente (busca), endereço (pré-preenchido, editável → recalcula o frete), data prevista, tipo (entrega/balcão), observações, itens (produto + quantidade; preço vem do sistema), frete e total ao vivo, forma de pagamento.
- Tabela: filtros (data, status, cliente, canal) e exportação CSV.

### KDS (cozinha)
Fila de `em_producao` em cartões grandes (legível a 2 m), com o tempo no status destacado em âmbar acima do tempo médio de preparo. Para manufaturados, mostra a quantidade a produzir. Botão grande **Concluir preparo** (P05c).

### Expedição / entregas
Lista de `pronto_para_entrega` → **Despachar** (opcional: escolher o entregador). Entregas em andamento: cliente, endereço, entregador, veículo, tempo decorrido; o CSP fica oculto até clicar. **Painel de exceções:** estornos piscando em vermelho com o motivo; ações "Redespachar" ou "Cancelar (Master)".

### Cadastros
- **Colaboradores:** nome, CPF (máscara), telefone (máscara; salva dígitos com 55), e-mail, endereço, função, data de início, jornada semanal, custo/hora e salário (só Master vê e edita), status. `telegram_chat_id` só leitura, com o selo "Homologado em …" ou "Aguardando homologação" e o botão "Copiar instruções para o colaborador". Lista com filtros (função, status); ações Editar / Inativar.
- **Clientes:** razão social/nome, nome fantasia, CPF/CNPJ, IE, e-mail, responsável, telefone (alterar zera o Telegram, com aviso), endereço com CEP (autopreenche) + mini-mapa com pino arrastável (RN19), dias de entrega (checkbox), horário preferencial, observações, perfil comercial (Gestor/Master), status. Lista: nome, telefone, estado do cadastro, dias de entrega, última compra. Aba **Leads:** leads em andamento, expirados, bloqueados (botão "Desbloquear" → T11, com justificativa).
- **Fornecedores:** dados gerais + endereço (RN19) + prazo de pagamento + grade de horários seg–dom (aberto/fechado, abertura, intervalo, fechamento); "última atualização por {nome} em {data}" (RN03).

### Produtos, ficha técnica e precificação
- **Produto:** nome, descrição, unidade, marca, tipo (COMPRADO/MANUFATURADO), fornecedor (só comprado), vendável, controla estoque, ativo.
- **Ficha técnica** (aparece só em MANUFATURADO): grade de insumos (só COMPRADO) com quantidade por unidade **ou** "rendimento do lote" (ex.: "para 100 coxinhas: 1 L de óleo"; o sistema divide). Mostra o custo calculado ao vivo (RN04). Salvar substitui a ficha inteira numa transação.
- **Precificação:** custo unitário (só leitura em manufaturado), custo operacional, % de lucro, preço sugerido × preço de venda (editável pelo Master), estoque mínimo, estoque atual (só leitura). Linha vermelha se `estoque_atual ≤ estoque_minimo` (RN08).

### Estoque
- **Entrada de NF:** fornecedor, número da NF, produto (COMPRADO), quantidade (3 casas), custo unitário **ou** valor total (um calcula o outro), validade do lote, data da compra, marca, veículo usado. Total ao vivo. Botão **Consolidar nota e provisionar financeiro** (RN05 + RN13 numa transação). Avisa se o produto ficou abaixo do mínimo.
- **Baixas:** produto, quantidade, motivo, lote (obrigatório em VENCIMENTO), observação.
- **Lotes:** por produto, ordenados por PEPS, com status e validade (vencendo em 3 dias em âmbar).
- **Alertas:** produtos abaixo do mínimo.

### Produção
Nova OP antecipada: produto manufaturado, quantidade, responsável, **simulação de custo e da lista de insumos** antes de confirmar (lotes que seriam consumidos). Lista de OPs (antecipadas e automáticas, com link para o pedido) e detalhe com os insumos consumidos (auditoria PEPS).

### Financeiro (Master)
- **Extrato:** período; cards Receitas · Despesas · Saldo; movimentos com data de competência e de caixa. Exportação CSV para o contador.
- **Recebimentos:** status (badge), valor, pedido, forma, vencimento. Ações: Confirmar recebimento manual · Ver comprovante.
- **Comprovantes (RN23):** fila de `AGUARDANDO_CONFERENCIA`; imagem/PDF lado a lado com os dados do pedido; **Aprovar** / **Recusar** (motivo).
- **Pagamentos:** status, categoria, descrição, valor, vencimento. Ações: Marcar como pago (RN14) · Nova despesa manual (categoria da lista fechada, descrição, valor, vencimento, colaborador para salário).

### Frota
- **Veículos:** placa (máscara, única), marca, modelo, ano, tipo, propriedade, km inicial, entregador responsável (só entregadores ativos), status. Excluir só aparece para Master e só sem histórico.
- **Gastos:** veículo, tipo, valor, data, odômetro, litros (combustível), status de pagamento.
- **Relatório Cep (RN16):** período; por veículo: custo total, nº de entregas, Cep, km rodados (hodômetro), R$/km, km/L; ⚠️ se `Cep > teto`.
- **Mapa ao vivo:** posição atual de cada veículo (Leaflet + tiles OSM), status (🟢 < 5 min · 🟡 5–10 min · ⚪ > 10 min), trilha da viagem em andamento.
- **Viagens:** lista por veículo/entregador/data com distância e trajeto.

### Sistema
- **Configurações (Master):** aba 1 empresa (razão social, fantasia, CNPJ, telefone, endereço da sede com geocodificação); aba 2 operação do bot (horário de abertura e fechamento, status OPERANDO/EM_MANUTENCAO, mensagem de manutenção); aba 3 regras e taxas (frete isento, taxa base, valor por km, raio máximo, tempo médio de preparo, velocidade média, fator de rota, teto de terceirização); aba 4 PIX (chave, cidade); aba 5 hodômetro (precisão máxima, distância mínima, intervalo).
- **Permissões (Master):** lista de colaboradores e edição de perfil (nunca MASTER).
- **Logs:** `log_sistema`, `log_pedidos`, `log_entregas`, `log_clientes`, `historico_estados`, com filtros.

## Formulário público de cadastro (`/cadastro`)
Campos: nome, e-mail, telefone (chave única). Ao enviar (T01): QR code e link do bot com a instrução **"Acesse @{bot} com o MESMO número que você informou"** (o `@{bot}` vem da configuração do ambiente)**. Se o telefone já existir (T09): mensagem genérica, sem revelar dados. Link para a política de privacidade.
