import { z } from "zod";
import { requireSession } from "@/lib/auth/server";
import { RoadmapWorkspace } from "@/features/roadmap/components/roadmap-workspace";
export default async function Page({ searchParams }: { searchParams: Promise<{ analysis?: string }> }) { const session = await requireSession(); const analysis = z.uuid().safeParse((await searchParams).analysis); return <RoadmapWorkspace userId={session.user.id} initialAnalysis={analysis.success ? analysis.data : ""} />; }
