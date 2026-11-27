import { requireSession } from "@/lib/auth/server";
import { CoachWorkspace } from "@/features/ai-coach/components/coach-workspace";

export default async function Page() {
  const session = await requireSession();
  return <CoachWorkspace userId={session.user.id} />;
}
