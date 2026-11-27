import { z } from "zod";
export const jobMetadataSchema = z.object({ role_title: z.string().trim().max(150), company_name: z.string().trim().max(150) });
export const jobTextSchema = jobMetadataSchema.extend({ job_description: z.string().trim().min(50, "Enter at least 50 characters.").max(30000) });
export const jobUrlSchema = jobMetadataSchema.extend({ url: z.url().refine(value => /^https?:\/\//i.test(value), "Use an HTTP or HTTPS URL.") });
export const jobSummarySchema = z.object({ id: z.uuid(), role_title: z.string().nullable(), company_name: z.string().nullable(), source_type: z.string(), source_url: z.string().nullable(), created_at: z.string() });
export const jobDetailSchema = jobSummarySchema.extend({ workspace_id: z.uuid(), original_filename: z.string().nullable(), content_type: z.string().nullable(), raw_text: z.string().nullable(), normalized_text: z.string().nullable(), updated_at: z.string() });
export const jobFileTypes: Record<string, string> = { pdf: "application/pdf", png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", webp: "image/webp" };
export function jobFileError(file: { name: string; size: number; type: string }, kind: "pdf" | "image") {
 const ext = file.name.split(".").pop()?.toLowerCase() || "";
 if (!(kind === "pdf" ? ext === "pdf" : ["png", "jpg", "jpeg", "webp"].includes(ext))) return kind === "pdf" ? "Choose a PDF file." : "Choose a PNG, JPG or WEBP image.";
 if (!file.size || file.size > 5 * 1024 * 1024) return "Choose a non-empty file up to 5 MB.";
 if (file.type && file.type !== jobFileTypes[ext]) return "The file type does not match its extension.";
 return null;
}
export type JobSummary = z.infer<typeof jobSummarySchema>;
export type JobDetail = z.infer<typeof jobDetailSchema>;
