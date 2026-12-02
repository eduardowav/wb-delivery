/**
 * Formatação padrão BR (RN17). Valores monetários chegam da API como string
 * decimal ("1250.50") para não perder precisão (RN18); só viram texto aqui.
 */

const TIME_ZONE = 'America/Belem'

const money = new Intl.NumberFormat('pt-BR', {
  style: 'currency',
  currency: 'BRL',
})
const date = new Intl.DateTimeFormat('pt-BR', { timeZone: TIME_ZONE })
const dateTime = new Intl.DateTimeFormat('pt-BR', {
  timeZone: TIME_ZONE,
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

/** "1250.5" → "R$ 1.250,50" (o espaço não separável do Intl vira espaço comum). */
export function formatMoney(value: string): string {
  return money.format(Number(value)).replace(/\s/g, ' ')
}

/** "2026-12-02" ou ISO com hora → "02/12/2026" no fuso de Belém. */
export function formatDate(value: string): string {
  const iso = /^\d{4}-\d{2}-\d{2}$/.test(value) ? `${value}T12:00:00Z` : value
  return date.format(new Date(iso))
}

/** ISO → "02/12/2026 11:30" no fuso de Belém. */
export function formatDateTime(value: string): string {
  return dateTime.format(new Date(value)).replace(',', '')
}

/** Aceita "1.250,50", "1250,5" ou "1250.50" e devolve "1250.50" para a API. */
export function parseMoneyInput(input: string): string | null {
  const cleaned = input.replace(/[R$\s]/g, '')
  if (!/^\d{1,3}(\.\d{3})*(,\d{1,2})?$|^\d+([.,]\d{1,2})?$/.test(cleaned)) return null
  const normalized = cleaned.includes(',') ? cleaned.replace(/\./g, '').replace(',', '.') : cleaned
  const [int, dec = ''] = normalized.split('.')
  return `${int}.${dec.padEnd(2, '0')}`
}
