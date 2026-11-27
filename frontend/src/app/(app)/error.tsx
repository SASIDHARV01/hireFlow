"use client";

import Link from "next/link";
import { Button, buttonStyles } from "@/components/ui/button";
import { SystemPanel } from "@/components/ui/system-panel";
import { TerminalLabel } from "@/components/ui/terminal-label";

export default function WorkspaceError({ reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <SystemPanel role="alert" className="mx-auto max-w-2xl bg-background">
      <TerminalLabel>Workspace interruption</TerminalLabel>
      <h1 className="mt-4 text-3xl font-semibold">This part of your workspace could not open.</h1>
      <p className="mt-4 text-sm leading-7 text-muted">Your saved data has not been changed. Try loading the page again, or return to the overview.</p>
      <div className="mt-6 flex flex-wrap gap-3"><Button onClick={reset}>Try again</Button><Link href="/dashboard" className={buttonStyles("secondary")}>Return to overview</Link></div>
    </SystemPanel>
  );
}
