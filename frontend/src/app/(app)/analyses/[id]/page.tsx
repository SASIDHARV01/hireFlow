import { requireSession } from "@/lib/auth/server";
import { AnalysisDetail } from "@/features/analysis/components/analysis-detail";
import { notFound } from "next/navigation";
import { z } from "zod";
export default async function Page({ params }: { params: Promise<{ id: string }> }) { const session = await requireSession(); const parsed = z.uuid().safeParse((await params).id); if (!parsed.success) notFound(); return <AnalysisDetail id={parsed.data} userId={session.user.id} />; }
