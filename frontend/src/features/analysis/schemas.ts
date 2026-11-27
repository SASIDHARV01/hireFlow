import { z } from "zod";
export const analysisCreateSchema = z.object({ resume_id: z.uuid("Choose a resume."), job_description_id: z.uuid("Choose a job description.") });
const skillGapSchema = z.object({ skill: z.string(), category: z.string(), priority: z.string(), requirement_level: z.string(), reason: z.string(), recommendation: z.string() });
const score = z.number().min(0).max(100).nullable();
export const analysisSchema = z.object({
 id: z.uuid(), workspace_id: z.uuid(), resume_id: z.uuid(), job_description_id: z.uuid(), status: z.string(),
 match_score: score, skill_match_score: score, semantic_similarity_score: score,
 resume_skills: z.array(z.string()).nullable(), job_description_skills: z.array(z.string()).nullable(), matched_skills: z.array(z.string()).nullable(), missing_skills: z.array(z.string()).nullable(),
 strengths: z.string().nullable(), weaknesses: z.string().nullable(), skill_gaps: z.array(skillGapSchema).nullable(), top_skill_gaps: z.array(skillGapSchema).nullable(),
 learning_plan: z.array(z.object({ order: z.number().int(), skill: z.string(), priority: z.string(), estimated_days: z.number().int(), goal: z.string() })).nullable(), created_at: z.string(), updated_at: z.string(),
});
export type Analysis = z.infer<typeof analysisSchema>;
export const scoreLabel = (value: number | null) => value === null ? "Unavailable" : `${Math.round(value * 10) / 10}%`;
