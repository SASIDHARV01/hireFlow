import { PublicHeader } from "@/features/landing/components/public-header";

export default function PublicLayout({ children }: { children: React.ReactNode }) {
  return <div className="flex min-h-screen flex-col"><PublicHeader /><main id="main-content" tabIndex={-1} className="w-full flex-1">{children}</main><footer className="mx-auto grid w-full max-w-7xl gap-6 border-t border-border px-5 py-9 text-sm text-muted sm:grid-cols-3 sm:items-end"><div><p className="font-semibold text-foreground">HireFlow<span className="text-primary">.</span></p><p className="mt-2 text-xs">Career intelligence for the next useful move.</p></div><p className="font-mono text-[9px] uppercase tracking-[0.16em] sm:text-center">Resume → Role → Gaps → Roadmap</p><p className="text-xs sm:text-right">A clearer way forward.</p></footer></div>;
}
