# DESIGN.md — WB Delivery (direção inicial)

> **Status: direção inicial, escrita no kickoff antes de existir tela.** O Impeccable escreve o DESIGN.md definitivo a partir do mundo construído. Depois das primeiras telas (shell + Kanban), rode `/impeccable document` e escolha **merge**. Até lá, estes tokens são o contrato.

## Modo e combo de design

- **Superfície:** produto em modo **Operate** (painel, KDS, expedição) · `/cadastro` é uma página curta de conversão · Mini App é uma ferramenta de campo.
- **Vibe escolhida:** *ferramenta densa e clara* — referência de disciplina: Linear, Stripe Dashboard. **Anti-referências:** "dashboard de template" com cards coloridos e gradientes, apps de delivery de consumidor (iFood: fotos grandes, promo), glassmorphism, ícones 3D.
- **Combo:** Impeccable (`shape` → `craft` → `critique`/`audit`/`polish`) + **Emil Kowalski** (`emil-design-eng`) para motion e microinterações + `ui-ux-pro-max` só como consulta de guidelines. Motion **sutil**. Sem Figma: o design nasce no código.
- **Por quê:** é sistema de gestão com muita informação e pressa; a identidade aparece na precisão (números tabulares, estados claros, ritmo), não em decoração.

## Cor

Neutros quentes ("farinha e carvão") e um único acento de marca ("urucum"). **Cor de status só para status.**

| Token | Claro | Escuro | Uso |
|---|---|---|---|
| `--bg` | `#FAF8F5` | `#141210` | fundo da app |
| `--surface` | `#FFFFFF` | `#1C1916` | cartões, painéis |
| `--surface-2` | `#F2EFEA` | `#24201C` | hover, linhas zebradas, colunas do Kanban |
| `--border` | `#E4DFD7` | `#332E28` | divisórias (1px) |
| `--text` | `#1F1B17` | `#F2EEE8` | texto principal |
| `--text-muted` | `#6B635A` | `#A39A8F` | rótulos, metadados |
| `--brand` | `#C2410C` | `#F97316` | ação primária, seleção, wordmark |
| `--brand-fg` | `#FFFFFF` | `#1A0E06` | texto sobre `--brand` |
| `--ok` | `#15803D` | `#4ADE80` | pago, concluído, entregue |
| `--warn` | `#B45309` | `#FBBF24` | aguardando, atrasando, estoque perto do mínimo |
| `--danger` | `#B91C1C` | `#F87171` | estorno, estoque crítico, pagamento pendente bloqueando |
| `--info` | `#1D4ED8` | `#60A5FA` | em produção, em rota |
| `--focus` | `#C2410C` 2px + offset 2px | idem | anel de foco |

Status sempre com **cor + ícone + texto** (nunca só cor). Contraste AA verificado para texto sobre `--surface`.

## Tipografia

| Papel | Fonte | Notas |
|---|---|---|
| UI e texto | **Instrument Sans** (variável, 400–700) | legível em densidade, personalidade discreta |
| Números, códigos, IDs | **JetBrains Mono** 500 | `font-variant-numeric: tabular-nums` em tabelas, valores, CSP (`A123`), placas |

Escala (rem, base 16): `12 / 13 / 14 (corpo do painel) / 16 / 20 / 24 / 32`. KDS: `24 / 32 / 48`. Altura de linha 1.4 (texto) e 1.2 (títulos). Peso de título 600; nunca 800+.

## Espaço, raio, sombra

- Espaço em base 4: `4, 8, 12, 16, 20, 24, 32, 48`. Densidade padrão: linha de tabela 36px; KDS: alvo de toque ≥ 56px.
- Raio: `4` (inputs, badges), `8` (cartões), `12` (modais/drawers). Nada de pílula em botão retangular.
- Sombra: só em camadas flutuantes (drawer, popover, toast): `0 8px 24px rgb(0 0 0 / .12)`. Cartões usam borda, não sombra.

## Componentes base (`frontend/src/components/ui`)
Button (primary/secondary/ghost/danger; loading), Input/Select/Combobox com máscara BR (CPF, CNPJ, telefone, CEP, moeda), DatePicker DD/MM/AAAA, Badge de status (mapa único status→cor→ícone→rótulo), Table densa com coluna numérica à direita, Kanban column/card, Drawer lateral (rastreabilidade do pedido), Dialog de confirmação com reautenticação (cancelamento Master), Toast (Sonner), EmptyState, Skeleton, Map pin (Leaflet), Stepper da máquina de estados.

## Motion (princípios do Emil Kowalski)

| Token | Valor | Uso |
|---|---|---|
| `--ease-out` | `cubic-bezier(0.23, 1, 0.32, 1)` | entradas, drawer, toast |
| `--ease-in-out` | `cubic-bezier(0.77, 0, 0.175, 1)` | mover elemento já visível (card entre colunas) |
| `--dur-fast` | 120ms | hover, press (`scale(0.97)` no botão) |
| `--dur-base` | 180ms | dropdown, popover, badge mudando |
| `--dur-slow` | 240ms | drawer, card novo entrando no Kanban |

Regras:
- Animar só `transform` e `opacity`. Nada de animar `height`/`width` em listas grandes.
- Card novo no Kanban: entra com `opacity 0 → 1` + `translateY(4px → 0)` em 240ms e **destaque de 2s** (anel `--brand`) — é o substituto visual do alerta sonoro.
- Estorno: o bloco pulsa 2× em `--danger` e para. Nada piscando para sempre.
- Ações repetidas no teclado (atalhos, navegação de lista) **não animam**.
- Popovers e dropdowns abrem a partir da origem (`transform-origin` no gatilho).
- `prefers-reduced-motion: reduce` → só opacidade, 0–120ms.
- Biblioteca: `motion` (Framer Motion) só onde CSS não resolve (layout do Kanban).

## Telas-chave e a regra de cada uma
- **Kanban:** colunas = estados oficiais; card mostra número (mono), cliente, valor (mono, à direita), tempo no status, canal, trava RN10 (🟢/🔴) e 📎.
- **Drawer de rastreabilidade:** 4 blocos fixos (comercial, linha do tempo, itens/manufatura, logística).
- **KDS:** fundo `--bg` escuro por padrão, cartões grandes, tempo no status crescendo de `--text` para `--warn` para `--danger`.
- **Expedição:** CSP oculto (`••••`) até clicar; exceções no topo.
- **/cadastro:** uma coluna, 3 campos, botão `--brand`; depois do envio, QR grande e instrução em uma frase.
- **Mini App:** usa o tema do Telegram (`themeParams`) para fundo e texto, mantendo `--brand` só no botão principal "Iniciar/Finalizar viagem" (alvo ≥ 64px).

## Acessibilidade
Foco visível sempre; ordem de tab lógica; atalhos do Kanban (`J/K` mover, `Enter` abrir) documentados no `?`; rótulos em todos os inputs; mensagens de erro ligadas ao campo (`aria-describedby`); alertas sonoros com equivalente visual e opção de silenciar.

## Regras de uso
- Nada de cor solta no código: só tokens de `frontend/src/design/`.
- Antes de dar uma tela como pronta: `/impeccable audit` e estados vazio/carregando/erro.
- Formatação BR sempre pelos helpers de `lib/format` (RN17).
