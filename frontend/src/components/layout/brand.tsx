import Link from "next/link";

export function Brand() {
  return <Link href="/" aria-label="HireFlow home" className="inline-flex items-center gap-3"><span aria-hidden="true" className="flex size-10 items-center justify-center rounded-xl bg-primary font-mono text-lg text-background">&gt;_</span><span><span className="block text-lg font-semibold tracking-tight">HireFlow<span className="text-primary">.</span></span><span className="block font-mono text-[9px] uppercase tracking-[0.15em] text-muted">Career intelligence</span></span></Link>;
}
