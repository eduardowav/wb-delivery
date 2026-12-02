import { useQuery } from '@tanstack/react-query'

import { getHealth } from '../lib/api'

/**
 * Esqueleto que anda: prova que painel → API está ligado.
 * Some quando o shell do painel (login + menu por perfil) existir.
 */
export function SystemStatus() {
  const health = useQuery({ queryKey: ['health'], queryFn: getHealth, retry: false })

  return (
    <section
      aria-labelledby="status-title"
      className="w-full max-w-sm rounded-md border border-border bg-surface p-5"
    >
      <h2 id="status-title" className="text-xs font-semibold uppercase tracking-wide text-muted">
        Sistema
      </h2>

      {health.isPending && (
        <p className="mt-3 flex items-center gap-2" role="status">
          <span aria-hidden className="size-2 animate-pulse rounded-full bg-muted" />
          Conectando à API…
        </p>
      )}

      {health.isError && (
        <div className="mt-3" role="alert">
          <p className="flex items-center gap-2 font-semibold text-danger">
            <span aria-hidden>✕</span> API indisponível
          </p>
          <p className="mt-1 text-muted">
            Suba o backend com <code className="tabular">just dev</code> e tente de novo.
          </p>
          <button
            type="button"
            onClick={() => health.refetch()}
            className="mt-3 rounded-sm border border-border px-3 py-1.5 font-medium transition-transform duration-(--dur-fast) ease-out hover:bg-surface-2 active:scale-[0.97]"
          >
            Tentar de novo
          </button>
        </div>
      )}

      {health.isSuccess && (
        <dl className="mt-3 grid grid-cols-[auto_1fr] gap-x-6 gap-y-1">
          <dt className="text-muted">API</dt>
          <dd className="flex items-center gap-2 font-semibold text-ok">
            <span aria-hidden>●</span> No ar
          </dd>
          <dt className="text-muted">Ambiente</dt>
          <dd className="tabular">{health.data.env}</dd>
          <dt className="text-muted">Versão</dt>
          <dd className="tabular">{health.data.version}</dd>
        </dl>
      )}
    </section>
  )
}
