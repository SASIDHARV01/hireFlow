import { z } from "zod";

const percentage = z.number().min(0).max(100);
const timestamp = z.string().refine(value => Number.isFinite(Date.parse(value)), "Invalid timestamp");
export const dashboardSchema = z.object({
  full_name: z.string(),
  email: z.string(),
  interested_field: z.string().nullable(),
  experience_level: z.string().nullable(),
  career_goal: z.string().nullable(),
  daily_learning_minutes: z.number().int().nullable(),
  onboarding_completed: z.boolean(),
  profile_completion_percentage: percentage,
  missing_profile_fields: z.array(z.string()),
  resume_count: z.number().int().nonnegative(),
  analysis_count: z.number().int().nonnegative(),
  roadmap_count: z.number().int().nonnegative(),
  latest_analysis: z.object({
    id: z.string(), match_score: percentage.nullable(), created_at: timestamp,
  }).nullable(),
  top_skill_gaps: z.array(z.object({
    skill: z.string(), priority: z.string(), requirement_level: z.string().nullable().optional(),
  })),
  active_roadmap: z.object({
    id: z.string(), title: z.string(), status: z.string(), progress_percentage: percentage,
  }).nullable(),
  roadmap_progress: percentage,
  score_trend: z.array(z.object({
    analysis_id: z.string(), match_score: percentage.nullable(), created_at: timestamp,
  })),
  recent_activity: z.array(z.object({ type: z.string(), title: z.string(), created_at: timestamp })),
});
export type DashboardSummary = z.infer<typeof dashboardSchema>;
