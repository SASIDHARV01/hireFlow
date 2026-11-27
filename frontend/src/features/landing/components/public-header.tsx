"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ArrowUpRight } from "lucide-react";
import { Brand } from "@/components/layout/brand";
import { buttonStyles } from "@/components/ui/button";
import { ThemeToggle } from "@/components/ui/theme-toggle";

export function PublicHeader() {
  const pathname = usePathname();
  const home = pathname === "/";

  return (
    <header className="sticky top-3 z-40 mx-auto w-[calc(100%-1.5rem)] max-w-7xl rounded-2xl border border-border/90 bg-background/85 px-4 py-3 shadow-[0_18px_60px_var(--glow-shadow)] backdrop-blur-xl sm:px-5">
      <div className="flex items-center justify-between gap-4">
        <Brand />
        {home && (
          <nav aria-label="Landing page sections" className="hidden items-center gap-7 text-sm text-muted lg:flex">
            <a href="#intelligence" className="transition-colors hover:text-primary">Intelligence</a>
            <a href="#workflow" className="transition-colors hover:text-primary">Workflow</a>
            <a href="#product" className="transition-colors hover:text-primary">Product</a>
          </nav>
        )}
        <div className="flex items-center gap-2">
          <ThemeToggle showLabel />
          {home ? (
            <>
              <Link href="/login" className="hidden min-h-11 items-center px-3 text-sm font-medium text-primary sm:inline-flex">Sign in</Link>
              <Link href="/register" className={buttonStyles()}>Start free <ArrowUpRight size={15} aria-hidden="true" /></Link>
            </>
          ) : pathname === "/register" ? (
            <Link href="/login" className="inline-flex min-h-11 items-center gap-1 px-2 text-sm font-medium text-primary">Log in <ArrowUpRight size={15} aria-hidden="true" /></Link>
          ) : (
            <span className="inline-flex min-h-11 items-center rounded-xl border border-border bg-surface px-4 text-sm font-medium text-primary">Sign in</span>
          )}
        </div>
      </div>
    </header>
  );
}
