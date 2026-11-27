export function DashboardLoading() {
  return <div aria-busy="true" aria-label="Loading career overview" className="space-y-6">
    <p role="status" className="font-mono text-xs text-muted">Loading your career overview…</p>
    <div aria-hidden="true" className="h-32 animate-pulse rounded-2xl bg-surface-strong" />
    <div aria-hidden="true" className="grid grid-cols-2 gap-4 lg:grid-cols-4">
      {[0, 1, 2, 3].map(index => <div key={index} className="h-36 animate-pulse rounded-2xl bg-surface-strong" />)}
    </div>
    <div aria-hidden="true" className="h-60 animate-pulse rounded-2xl bg-surface-strong" />
  </div>;
}
