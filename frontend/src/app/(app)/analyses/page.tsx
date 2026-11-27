import { requireSession } from "@/lib/auth/server";
import { AnalysisWorkspace } from "@/features/analysis/components/analysis-workspace";
import { z } from "zod";
export default async function Page({ searchParams }: { searchParams: Promise<{ job?: string }> }) { const session = await requireSession(); const params = await searchParams; const job = z.uuid().safeParse(params.job); return <AnalysisWorkspace userId={session.user.id} initialJob={job.success ? job.data : ""} />; }
