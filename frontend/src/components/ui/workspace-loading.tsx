export function WorkspaceLoading({ label = "Loading your workspace…" }: { label?: string }) {
  return (
    <div role="status" aria-busy="true" aria-label={label} className="space-y-6">
      <p className="font-mono text-xs uppercase tracking-widest text-muted">{label}</p>
      <div aria-hidden="true" className="space-y-5">
        <div className="h-8 w-56 max-w-full animate-pulse rounded-lg bg-surface-strong" />
        <div className="h-20 animate-pulse rounded-2xl bg-surface-strong" />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[0, 1, 2].map(index => <div key={index} className="h-40 animate-pulse rounded-2xl bg-surface-strong" />)}
        </div>
        <div className="h-52 animate-pulse rounded-2xl bg-surface-strong" />
      </div>
    </div>
  );
}
