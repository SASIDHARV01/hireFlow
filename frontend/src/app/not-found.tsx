import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { Brand } from "@/components/layout/brand";
import { buttonStyles } from "@/components/ui/button";
import { TerminalLabel } from "@/components/ui/terminal-label";

export default function NotFound() {
  return (
    <main id="main-content" className="mx-auto flex min-h-screen max-w-3xl flex-col justify-center px-5 py-16">
      <Brand />
      <TerminalLabel className="mt-14">404 / Route not found</TerminalLabel>
      <h1 className="mt-4 text-4xl font-semibold tracking-tight sm:text-6xl">This path does not lead anywhere yet.</h1>
      <p className="mt-5 max-w-xl text-base leading-8 text-muted">The link may be outdated, or the requested workspace record may no longer exist.</p>
      <Link href="/" className={`${buttonStyles()} mt-8 self-start`}><ArrowLeft size={16} aria-hidden="true" />Return to HireFlow</Link>
    </main>
  );
}
