import { redirect } from "next/navigation";
import { requireSession } from "@/lib/auth/server";
import { Brand } from "@/components/layout/brand";
import { SystemPanel } from "@/components/ui/system-panel";
import { TerminalLabel } from "@/components/ui/terminal-label";
import { ThemeToggle } from "@/components/ui/theme-toggle";
import { LogoutButton } from "@/features/auth/components/logout-button";
import { OnboardingForm } from "@/features/auth/components/onboarding-form";
import { SessionGuard } from "@/features/auth/components/session-guard";

export default async function OnboardingPage() {
  const session = await requireSession(false);
  if (session.workspace.onboarding_completed_at) redirect("/dashboard");
  return <SessionGuard initialSession={session}><div className="mx-auto max-w-3xl px-5 py-7"><header className="flex items-center justify-between gap-4"><Brand /><div className="flex items-center gap-2"><ThemeToggle /><LogoutButton /></div></header><main id="main-content" tabIndex={-1} className="py-12"><SystemPanel className="bg-background"><TerminalLabel>01 / Make it yours</TerminalLabel><h1 className="mt-3 text-3xl font-semibold">A little about your direction.</h1><p className="mt-3 leading-7 text-muted">Hi {session.user.full_name}. Tell us what you want to work toward. All fields except dream companies are required.</p><OnboardingForm workspace={session.workspace} /></SystemPanel></main></div></SessionGuard>;
}
