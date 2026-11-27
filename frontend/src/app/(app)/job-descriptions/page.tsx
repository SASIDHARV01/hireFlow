import { requireSession } from "@/lib/auth/server";
import { JobWorkspace } from "@/features/job-description/components/job-workspace";
export default async function Page() { const session = await requireSession(); return <JobWorkspace userId={session.user.id} />; }
