# Segurança e LGPD

## Pendência urgente
- [ ] **Revogar o token atual do bot** no @BotFather (`/revoke`): ele está em texto puro em `docs/referencias/legado/integracao-inicial-bot-telegram-CONTEM-TOKEN.docx`. Gerar outro e guardar só em variável de ambiente.
- [ ] Desativar o Web App antigo do Apps Script (URL também está no docx) e remover o webhook antigo (`deleteWebhook`) antes de apontar o novo.

## Checklist técnico

### Segredos
- [ ] Segredos só em variáveis de ambiente (Render, Cloudflare, `.env` local fora do git). `.env.example` sem valores.
- [ ] Hook do Claude bloqueia edição de `.env*`; **gitleaks** no pre-commit e no CI.
- [ ] Bots e projetos Supabase separados para teste e produção.
- [ ] `service_role` do Supabase **nunca** no frontend; o frontend usa só a chave pública (anon/publishable).

### Banco
- [ ] **RLS ligada em toda tabela** desde a primeira migration; política padrão negar.
- [ ] Políticas de leitura para o Realtime do painel por perfil (claims do JWT).
- [ ] Triggers append-only em logs, extrato, histórico e insumos consumidos.
- [ ] Rodar `get_advisors` (segurança e performance) depois de cada migration.
- [ ] Conexão da API com usuário próprio (não `postgres`), com o mínimo de privilégios.

### API
- [ ] Validação de entrada com Pydantic em toda rota; nenhum timestamp ou preço aceito do cliente.
- [ ] JWT do Supabase validado (JWKS, `aud`, `exp`); escopo `web_panel` checado no painel.
- [ ] Política de permissão em **todo** caso de uso (testes cobrindo "perfil X não pode Y").
- [ ] CORS restrito aos domínios do painel.
- [ ] Rate limit: `/cadastro` (por IP), login, webhook (por chat), aprovação de comprovante.
- [ ] Cloudflare Turnstile no formulário público.
- [ ] Erros sem vazar detalhe interno (mensagem genérica + id de correlação nos logs).

### Telegram
- [ ] Webhook com `secret_token` (header `X-Telegram-Bot-Api-Secret-Token`) e URL não adivinhável.
- [ ] Deduplicação por `update_id`.
- [ ] Contato aceito só via botão nativo e com `contact.user_id == from.id`.
- [ ] `initData` do Mini App validado por HMAC-SHA256 e `auth_date` recente (≤ 1 h).
- [ ] Login Widget do painel validado pelo hash; só colaboradores homologados com perfil web.
- [ ] CSP gerado com `secrets`; alerta após 3 erros; nunca aparece no card do entregador.
- [ ] Entregador nunca recebe valores (exceto "cobrar na entrega"), custos nem dados de outros pedidos.

### Arquivos
- [ ] Bucket `comprovantes` **privado**; leitura por URL assinada de curta duração (5 min) só para Master.
- [ ] Aceitar só JPEG/PNG/PDF até 5 MB; renomear com UUID.

### Dependências e CI
- [ ] Dependabot (pip, npm, GitHub Actions) semanal.
- [ ] `pip-audit` e `npm audit` no CI.

## LGPD

Dados pessoais tratados: nome, CPF/CNPJ, telefone, e-mail, endereço e coordenadas, `telegram_chat_id`, data de nascimento (clientes); dados contratuais e salário (colaboradores); trajetos GPS (entregadores); IP (tentativas de fraude); comprovantes de pagamento.

| Item | Como atende |
|---|---|
| Base legal | Execução de contrato (pedido e entrega); obrigação legal (dados fiscais); legítimo interesse (prevenção a fraude: IP, tentativas); trabalhistas (colaboradores e GPS em horário de trabalho) |
| Transparência | Política de privacidade no `/cadastro` e no comando `/privacidade`; aceite obrigatório no cadastro (T04) |
| Minimização | CPF opcional para PF; data de nascimento opcional; GPS só durante viagem ativa; pontos brutos apagados após 90 dias |
| Direito de acesso e exclusão | `/privacidade` → pedido registrado; Master atende pelo painel. Exclusão = **anonimização** (pedidos e caixa ficam por obrigação fiscal, sem dado pessoal) |
| Retenção | Leads cancelados/expirados anonimizados após 30 dias ([D30](decisoes-de-consolidacao.md)); logs de fraude 6 meses |
| Segurança | este checklist; acesso por perfil; logs de auditoria |
| Encarregado | o dono (Master) até haver outro responsável; contato na política |
| Material legado | planilhas com GPS real e docx com dados ficam **fora do git** (`docs/referencias/legado/` no `.gitignore`) |
| Repositório público | `seed.sql` só com dados falsos; nenhum print com dado real no README |
