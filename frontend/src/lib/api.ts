/** Cliente HTTP mínimo da API WB Delivery. Em dev, o Vite faz proxy para :8000. */

const BASE_URL = import.meta.env.VITE_API_URL ?? ''

export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

export async function apiGet<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: { Accept: 'application/json', ...init?.headers },
  })
  if (!response.ok) {
    throw new ApiError(response.status, `Falha ao chamar ${path} (${response.status})`)
  }
  return (await response.json()) as T
}

export type Health = { status: string; env: string; version: string }

export const getHealth = () => apiGet<Health>('/health')
