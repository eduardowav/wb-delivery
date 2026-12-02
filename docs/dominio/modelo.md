# Modelo de domínio — agregados, value objects e invariantes

Invariante = regra que **nunca** pode quebrar. Cada uma tem dono (o agregado que a protege) e, quando dá, uma segunda trava no banco.

## Value objects (`shared_kernel`)

| VO | Regras |
|---|---|
| `Money` | `Decimal`, moeda BRL, nunca `float`; soma/subtração só entre `Money`; arredonda (2 casas, HALF_UP) só em `.display()` ou ao persistir valor final |
| `Quantity` | `Decimal` com 3 casas, unidade (`UND`, `KG`, `LITRO`, `ML`, `BANDEJA`), não negativa |
| `UnitCost` | `Decimal` com 6 casas |
| `Phone` | só dígitos, DDI 55 + DDD + número (12–13 dígitos) |
| `Email` | formato válido, minúsculas |
| `Cpf` / `Cnpj` / `TaxId` | dígito verificador; `TaxId` detecta pelo tamanho |
| `Plate` | `AAA0A00` ou `AAA0000`, maiúsculas, sem hífen |
| `Address` | CEP, logradouro, número, complemento, bairro, cidade, UF; `one_line()` para geocodificar |
| `GeoPoint` | lat/long com limites válidos; `distance_km(other)` por Haversine |
| `DeliveryCode` | `^[A-Z][0-9]{3}$`; `generate()` com `secrets` |
| `Actor` | perfil + `employee_id` / `customer_id`; usado nas políticas |

## Agregados e invariantes

### `Customer` (customers)
- INV-C1 Telefone único entre clientes (banco: UNIQUE).
- INV-C2 Só vira `cliente_ativo` com nome, e-mail, telefone, chat_id, endereço **com coordenada** e aceite dos termos.
- INV-C3 Transições só pela máquina T01–T11; T04 é o único auto-loop.
- INV-C4 Mudar o telefone zera o `telegram_chat_id`.
- INV-C5 Perfil comercial faturado só é atribuído por Gestor/Master.

### `Employee` (access)
- INV-E1 CPF e telefone únicos; no máximo um MASTER.
- INV-E2 `telegram_chat_id` só é gravado pela homologação (contato nativo do próprio usuário + telefone igual + status ATIVO).
- INV-E3 INATIVO/SUSPENSO não executa nenhum caso de uso.

### `Product` (catalog), com `Recipe` e `Pricing`
- INV-P1 Ficha técnica só em MANUFATURADO; linhas só com insumos COMPRADO; sem repetir insumo.
- INV-P2 MANUFATURADO precisa de pelo menos 1 linha de ficha para ser vendável.
- INV-P3 `custo_unitario` de MANUFATURADO nunca é atribuído manualmente (RN04).
- INV-P4 `preco_venda ≥ 0`; mudar o preço não afeta itens já vendidos (RN09).

### `StockLot` / `StockItem` (inventory)
- INV-S1 `quantidade_em_estoque` entre 0 e `quantidade_adquirida`; só diminui.
- INV-S2 `custo_unitario` do lote é imutável (RN05).
- INV-S3 `estoque_atual` nunca fica negativo; falta de saldo aborta a operação inteira.
- INV-S4 Consumo de lote sempre do mais antigo disponível e não vencido (PEPS), com lock de linha.

### `ProductionOrder` (production)
- INV-OP1 Concluir gera exatamente os consumos da ficha × quantidade, todos registrados em `insumos_consumidos_producao`.
- INV-OP2 OP concluída não volta a pendente; consumos são imutáveis.

### `Order` (orders)
- INV-O1 `valor_total = Σ(quantidade × preco_unitario_venda) + taxa_entrega` sempre (RN09).
- INV-O2 Preço do item congelado na inclusão.
- INV-O3 Itens só mudam em `em_criacao`/`pendente`.
- INV-O4 Transições só pela máquina P01–P08 (+ P05b/c, P07b/c).
- INV-O5 `em_producao` só com trava financeira satisfeita (RN10).
- INV-O6 Cancelar a partir de `pronto_para_entrega` exige Master (RN11).
- INV-O7 Nunca `DELETE`.
- INV-O8 Pedido de ENTREGA só com coordenada de entrega e distância ≤ raio máximo.

### `Delivery` (delivery)
- INV-D1 No máximo uma entrega ativa por pedido.
- INV-D2 `entregador_id` é definido uma vez (primeiro aceite ou atribuição); outro entregador não aceita.
- INV-D3 Concluir exige CSP igual; estornar exige motivo.
- INV-D4 `entregue`/`estornada` são finais e imutáveis.

### `Receivable` / `Payable` / `CashLedger` (finance)
- INV-F1 Um recebimento por pedido.
- INV-F2 Virar PAGO gera exatamente uma linha no extrato (UNIQUE origem).
- INV-F3 Extrato append-only; estorno = contra-lançamento.
- INV-F4 Webhook do gateway é idempotente por `codigo_transacao_gateway`.

### `Vehicle` / `Trip` (fleet)
- INV-V1 Placa única; entregador responsável precisa ser ENTREGADOR ATIVO.
- INV-V2 `odometro_atual` só aumenta.
- INV-V3 Uma viagem `em_andamento` por veículo; pontos com precisão ruim ou salto impossível (> 200 km/h entre pontos) são descartados.
- INV-V4 Veículo em `manutencao` ou `baixado` não aparece para aceite.

## Eventos de domínio

`ClienteAtivado` · `LeadExpirado` · `ColaboradorHomologado` · `CustoDeInsumoAlterado` · `EstoqueAlterado` · `EstoqueBaixo` · `ProducaoConcluida` · `PedidoConfirmado` · `ProducaoIniciada` · `PreparoConcluido` · `EntregaDespachada` · `EntregaConcluida` · `EntregaEstornada` · `PedidoCancelado` · `PagamentoConfirmado` · `ComprovanteRecebido` · `GastoRegistrado` · `ConfiguracaoAlterada`.

Eles vão para a **outbox** na mesma transação; os consumidores (notificações Telegram, recálculo de custo, Realtime) leem dali.
