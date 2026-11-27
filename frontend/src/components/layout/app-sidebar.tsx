"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutDashboard, FileText, BriefcaseBusiness, ScanLine, Route, MessagesSquare, Settings } from "lucide-react";
import { Brand } from "@/components/layout/brand";
import { TerminalLabel } from "@/components/ui/terminal-label";
import { cn } from "@/lib/utils";

const upcoming = [
  { label: "Settings", icon: Settings },
];

export function AppSidebar() {
  const pathname = usePathname();
  return (
    <aside className="border-b border-border bg-background p-5 md:fixed md:inset-y-0 md:left-0 md:flex md:w-64 md:flex-col md:border-r md:border-b-0 md:p-6">
      <Brand />
      <nav aria-label="Workspace navigation" className="mt-7">
        <TerminalLabel>Workspace</TerminalLabel>
        <Link href="/dashboard" aria-current={pathname === "/dashboard" ? "page" : undefined} className={cn("mt-3 flex min-h-11 items-center gap-3 rounded-xl px-3 text-sm", pathname === "/dashboard" && "bg-surface-strong font-medium text-primary")}><LayoutDashboard size={18} aria-hidden="true" />Overview</Link>
        <Link href="/resumes" aria-current={pathname === "/resumes" ? "page" : undefined} className={cn("mt-2 flex min-h-11 items-center gap-3 rounded-xl px-3 text-sm", pathname === "/resumes" && "bg-surface-strong font-medium text-primary")}><FileText size={18} aria-hidden="true" />Resumes</Link>
        {[{ href: "/job-descriptions", label: "Job descriptions", icon: BriefcaseBusiness }, { href: "/analyses", label: "Analyses", icon: ScanLine }, { href: "/roadmap", label: "Roadmap", icon: Route }, { href: "/coach", label: "AI career coach", icon: MessagesSquare }].map(({ href, label, icon: Icon }) => <Link key={href} href={href} aria-current={pathname.startsWith(href) ? "page" : undefined} className={cn("mt-2 flex min-h-11 items-center gap-3 rounded-xl px-3 text-sm", pathname.startsWith(href) && "bg-surface-strong font-medium text-primary")}><Icon size={18} aria-hidden="true" />{label}</Link>)}
        <details className="mt-2 md:hidden"><summary className="cursor-pointer px-3 py-3 text-sm text-muted">Upcoming tools</summary><ul>{upcoming.map(({ label, icon: Icon }) => <li key={label} className="flex items-center gap-3 px-3 py-3 text-sm text-muted"><Icon size={17} aria-hidden="true" />{label}<span className="ml-auto text-[10px]">Soon</span></li>)}</ul></details>
        <ul className="mt-2 hidden space-y-1 md:block">{upcoming.map(({ label, icon: Icon }) => <li key={label} className="flex min-h-11 items-center gap-3 px-3 text-sm text-muted"><Icon size={17} aria-hidden="true" />{label}<span className="ml-auto font-mono text-[9px] uppercase">Soon</span></li>)}</ul>
      </nav>
      <div className="mt-auto hidden pt-8 md:block"><div className="rounded-xl border border-border bg-surface p-4"><TerminalLabel>A little more direction.</TerminalLabel><p className="mt-2 text-sm leading-6 text-muted">Your next chapter starts with a clearer picture.</p></div><p className="mt-5 font-mono text-[10px] text-muted">HIREFLOW / YOUR WORKSPACE</p></div>
    </aside>
  );
}
