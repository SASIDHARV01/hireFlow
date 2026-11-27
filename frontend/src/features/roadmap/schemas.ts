import { z } from "zod";
export const itemStatusSchema = z.enum(["not_started", "in_progress", "completed"]);
export const statusUpdateSchema = z.object({ status: itemStatusSchema });
export const roadmapGenerateSchema = z.object({ analysis_id: z.uuid("Choose an analysis with a learning plan.") });
export const roadmapItemSchema = z.object({
 id: z.uuid(), skill: z.string(), title: z.string(), description: z.string().nullable(), priority: z.string(),
 estimated_days: z.number().int(), position: z.number().int(), status: itemStatusSchema, started_at: z.string().nullable(), completed_at: z.string().nullable(),
});
export const roadmapSchema = z.object({
 id: z.uuid(), workspace_id: z.uuid(), analysis_id: z.uuid(), title: z.string(), status: z.enum(["active", "in_progress", "completed"]), progress_percentage: z.number().min(0).max(100),
 items: z.array(roadmapItemSchema), completed_at: z.string().nullable(), created_at: z.string(), updated_at: z.string(),
});
export type Roadmap = z.infer<typeof roadmapSchema>;
export type RoadmapItem = z.infer<typeof roadmapItemSchema>;
export type ItemStatus = z.infer<typeof itemStatusSchema>;
export const statusLabels: Record<string, string> = { active: "Ready to start", not_started: "Not started", in_progress: "In progress", completed: "Completed" };
export const statusLabel = (status: string) => statusLabels[status] ?? status;
export const orderedItems = (items: RoadmapItem[]) => [...items].sort((a,b) => a.position - b.position);
export const roadmapDate = (value: string) => new Date(value).toLocaleDateString("en", { year: "numeric", month: "short", day: "numeric", timeZone: "UTC" });
