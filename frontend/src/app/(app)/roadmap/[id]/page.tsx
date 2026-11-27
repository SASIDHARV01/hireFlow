import { z } from "zod";
import { notFound } from "next/navigation";
import { requireSession } from "@/lib/auth/server";
import { RoadmapDetail } from "@/features/roadmap/components/roadmap-detail";
export default async function Page({ params }: { params: Promise<{ id: string }> }) { const session = await requireSession(); const id = z.uuid().safeParse((await params).id); if (!id.success) notFound(); return <RoadmapDetail userId={session.user.id} id={id.data} />; }
