import { z } from "zod";

export const MAX_RESUME_SIZE = 5 * 1024 * 1024;
export const resumeSchema = z.object({
  id: z.uuid(), workspace_id: z.uuid(), is_active: z.boolean(),
  original_filename: z.string(), content_type: z.string(), file_size_bytes: z.number().int().nonnegative(),
  version: z.number().int(), created_at: z.string(), updated_at: z.string(),
});
export const resumeDetailSchema = resumeSchema.extend({ extracted_text: z.string().nullable() });
export const generationSchema = z.object({ job_description_id: z.uuid("Choose a saved job description.") });
export const jobSummarySchema = z.object({
  id: z.uuid(), role_title: z.string().nullable(), company_name: z.string().nullable(),
  source_type: z.string(), source_url: z.string().nullable(), created_at: z.string(),
});
export const improvementSchema = z.object({
  resume_id: z.uuid(), job_description_id: z.uuid(), total_bullets: z.number().int(), weak_bullet_count: z.number().int(),
  bullets: z.array(z.object({ bullet: z.string(), issues: z.array(z.string()), needs_improvement: z.boolean(), suggested_rewrite: z.string().nullable() })),
  structured_resume: z.array(z.object({ name: z.string(), lines: z.array(z.string()) })),
  missing_jd_skills: z.array(z.string()), keyword_suggestions: z.array(z.object({ skill: z.string(), suggestion: z.string() })),
});
export const comparisonSchema = z.object({
  original_resume_id: z.uuid(), improved_resume_id: z.uuid(), total_changes: z.number().int().nonnegative(),
  changes: z.array(z.object({ type: z.string(), original: z.string(), improved: z.string() })),
});
export function uploadError(file: { name: string; size: number; type: string }): string | null {
  if (!/\.(pdf|docx)$/i.test(file.name)) return "Choose a PDF or DOCX resume.";
  if (!file.size) return "The file is empty. Choose a resume with readable text.";
  if (file.size > MAX_RESUME_SIZE) return "Resume files must be 5 MB or smaller.";
  const types = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"];
  if (file.type && !types.includes(file.type)) return "This file type is not supported.";
  return null;
}
export type Resume = z.infer<typeof resumeSchema>;
export type ResumeDetail = z.infer<typeof resumeDetailSchema>;
export type JobSummary = z.infer<typeof jobSummarySchema>;
export type Improvement = z.infer<typeof improvementSchema>;
export type Comparison = z.infer<typeof comparisonSchema>;
