export function StatusDot({ label = "WORKSPACE PREVIEW" }: { label?: string }) {
  return <span className="inline-flex items-center gap-2 font-mono text-[10px] tracking-widest text-muted"><span aria-hidden="true" className="size-1.5 rounded-full bg-primary" />{label}</span>;
}
