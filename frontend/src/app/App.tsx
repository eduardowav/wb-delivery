import { SystemStatus } from './SystemStatus'

export function App() {
  return (
    <div className="flex min-h-dvh flex-col">
      <header className="flex h-14 items-center border-b border-border bg-surface px-6">
        <span className="text-base font-semibold tracking-tight">
          WB <span className="text-brand">Delivery</span>
        </span>
      </header>
      <main className="flex flex-1 items-start justify-center px-6 py-16">
        <SystemStatus />
      </main>
    </div>
  )
}
