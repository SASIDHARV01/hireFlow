import { z } from "zod";

export const coachMessageSchema = z.object({
  message: z.string().trim().min(2, "Write at least 2 characters.").max(5000, "Keep your message under 5,000 characters."),
});

export const chatRequestSchema = coachMessageSchema.extend({
  session_id: z.uuid().nullable(),
});

export const coachSourceSchema = z.object({
  document_id: z.string().nullable(),
  document_type: z.string().nullable(),
  score: z.number().nullable(),
  text: z.string().nullable(),
});

export const chatResponseSchema = z.object({
  session_id: z.uuid(),
  response: z.string().min(1),
  sources: z.array(coachSourceSchema),
});

export const chatMessageSchema = z.object({
  id: z.uuid(),
  role: z.enum(["user", "assistant"]),
  content: z.string(),
  created_at: z.string(),
});

export const chatSessionSummarySchema = z.object({
  id: z.uuid(),
  title: z.string().nullable(),
  created_at: z.string(),
  updated_at: z.string(),
});

export const chatSessionDetailSchema = chatSessionSummarySchema.extend({
  messages: z.array(chatMessageSchema),
});

export type CoachSource = z.infer<typeof coachSourceSchema>;
export type ChatResponse = z.infer<typeof chatResponseSchema>;
export type ChatMessage = z.infer<typeof chatMessageSchema>;
export type ChatSessionSummary = z.infer<typeof chatSessionSummarySchema>;
export type ChatSessionDetail = z.infer<typeof chatSessionDetailSchema>;

export function coachDate(value: string) {
  return new Date(value).toLocaleString("en", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
    timeZone: "UTC",
  });
}

export function sourceLabel(type: string | null) {
  const labels: Record<string, string> = {
    resume: "Resume",
    job_description: "Job description",
    analysis: "Analysis",
    roadmap: "Roadmap",
  };
  return type ? labels[type] ?? type.replaceAll("_", " ") : "Workspace context";
}

export function sourceHref(source: CoachSource) {
  if (source.document_type === "resume") return "/resumes";
  if (source.document_type === "job_description") return "/job-descriptions";
  if (source.document_type === "analysis" && source.document_id) return `/analyses/${source.document_id}`;
  if (source.document_type === "roadmap" && source.document_id) return `/roadmap/${source.document_id}`;
  return null;
}
