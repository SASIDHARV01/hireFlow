import { AppHeader } from "@/components/layout/app-header";
import { AppSidebar } from "@/components/layout/app-sidebar";
import { requireSession } from "@/lib/auth/server";
import { SessionGuard } from "@/features/auth/components/session-guard";

export default async function AppLayout({ children }: { children: React.ReactNode }) {
  const session = await requireSession();
  return <SessionGuard initialSession={session}><div className="min-h-screen"><AppSidebar /><div className="md:pl-64"><AppHeader name={session.user.full_name} /><main id="main-content" tabIndex={-1} className="mx-auto max-w-7xl px-5 py-8 md:px-10 md:py-10">{children}</main></div></div></SessionGuard>;
}
