"use client";

import Link from "next/link";
import { Button, buttonStyles } from "@/components/ui/button";
import { SystemPanel } from "@/components/ui/system-panel";
import { TerminalLabel } from "@/components/ui/terminal-label";

export default function PublicError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <div className="mx-auto flex min-h-[65vh] w-full max-w-7xl items-center px-5 py-12">
      <SystemPanel role="alert" className="mx-auto w-full max-w-xl bg-background">
        <TerminalLabel>HireFlow interruption</TerminalLabel>
        <h1 className="mt-4 text-3xl font-semibold">This page could not open.</h1>
        <p className="mt-4 text-sm leading-7 text-muted">Please try once more. If the issue continues, return to the landing page and start again.</p>
        <div className="mt-6 flex flex-wrap gap-3"><Button onClick={reset}>Try again</Button><Link href="/" className={buttonStyles("secondary")}>Return home</Link></div>
      </SystemPanel>
    </div>
  );
}
