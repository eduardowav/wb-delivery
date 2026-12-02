import { describe, expect, it } from 'vitest'

import { formatDate, formatDateTime, formatMoney, parseMoneyInput } from './format'

describe('formatMoney (RN17)', () => {
  it('usa R$, ponto de milhar e vírgula decimal', () => {
    expect(formatMoney('1250.5')).toBe('R$ 1.250,50')
    expect(formatMoney('8.50')).toBe('R$ 8,50')
    expect(formatMoney('0')).toBe('R$ 0,00')
  })
})

describe('formatDate (RN17)', () => {
  it('mostra DD/MM/AAAA sem pular dia por fuso', () => {
    expect(formatDate('2026-12-02')).toBe('02/12/2026')
  })

  it('converte para o fuso de Belém', () => {
    // 02:30 UTC = 23:30 do dia anterior em Belém (UTC-3)
    expect(formatDate('2026-12-02T02:30:00Z')).toBe('01/12/2026')
    expect(formatDateTime('2026-12-02T14:30:00Z')).toBe('02/12/2026 11:30')
  })
})

describe('parseMoneyInput', () => {
  it('aceita vírgula e ponto de milhar e normaliza para a API', () => {
    expect(parseMoneyInput('1.250,50')).toBe('1250.50')
    expect(parseMoneyInput('1250,5')).toBe('1250.50')
    expect(parseMoneyInput('R$ 8,50')).toBe('8.50')
    expect(parseMoneyInput('12')).toBe('12.00')
  })

  it('rejeita texto inválido', () => {
    expect(parseMoneyInput('abc')).toBeNull()
    expect(parseMoneyInput('1,2,3')).toBeNull()
  })
})
