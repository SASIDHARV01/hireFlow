import { requireSession } from "@/lib/auth/server";
import { ResumeWorkspace } from "@/features/resume/components/resume-workspace";
export default async function ResumesPage() {
  const session = await requireSession();
  return <ResumeWorkspace userId={session.user.id} />;
}
