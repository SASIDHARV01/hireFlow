import { notFound } from "next/navigation";
import { z } from "zod";
import { requireSession } from "@/lib/auth/server";
import { CoachWorkspace } from "@/features/ai-coach/components/coach-workspace";

export default async function Page({ params }: { params: Promise<{ id: string }> }) {
  const session = await requireSession();
  const id = z.uuid().safeParse((await params).id);
  if (!id.success) notFound();
  return <CoachWorkspace userId={session.user.id} sessionId={id.data} />;
}
