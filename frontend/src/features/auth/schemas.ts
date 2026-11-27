import { z } from "zod";

export const loginSchema = z.object({
  email: z.email("Enter a valid email address.").trim(),
  password: z.string().min(1, "Enter your password."),
});
export const registerSchema = loginSchema.extend({
  full_name: z.string().trim().min(2, "Use at least 2 characters.").max(100),
  password: z.string().min(8, "Use at least 8 characters.").max(128),
});
export const onboardingSchema = z.object({
  interested_field: z.string().trim().min(2, "Enter your field of interest.").max(100),
  experience_level: z.string().trim().min(2, "Enter your experience level.").max(50),
  career_goal: z.string().trim().min(3, "Describe your career goal.").max(255),
  dream_companies: z.array(z.string().trim().min(1).max(100)).max(10, "Add up to 10 companies."),
  daily_learning_minutes: z.number().int().min(15, "Choose at least 15 minutes.").max(720, "Choose at most 720 minutes."),
});
export const userSchema = z.object({ id: z.string(), full_name: z.string(), email: z.string() });
export const workspaceSchema = z.object({
  id: z.string(), user_id: z.string(),
  interested_field: z.string().nullable(), experience_level: z.string().nullable(),
  career_goal: z.string().nullable(), dream_companies: z.array(z.string()).nullable(),
  daily_learning_minutes: z.number().nullable(), onboarding_completed_at: z.string().nullable(),
  created_at: z.string(), updated_at: z.string(),
});
export const tokenSchema = z.object({ access_token: z.string().min(1), token_type: z.literal("bearer") });
export type LoginInput = z.infer<typeof loginSchema>;
export type RegisterInput = z.infer<typeof registerSchema>;
export type OnboardingInput = z.infer<typeof onboardingSchema>;
export type User = z.infer<typeof userSchema>;
export type Workspace = z.infer<typeof workspaceSchema>;
export type Session = { user: User; workspace: Workspace };
