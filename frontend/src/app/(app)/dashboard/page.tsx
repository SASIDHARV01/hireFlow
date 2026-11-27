import { DashboardShell } from "@/features/dashboard/components/dashboard-shell";
import { requireSession } from "@/lib/auth/server";

export default async function DashboardPage() {
  const session = await requireSession();
  return <DashboardShell userId={session.user.id} />;
}
