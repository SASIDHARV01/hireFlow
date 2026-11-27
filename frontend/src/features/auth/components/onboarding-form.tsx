"use client";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { onboardingSchema, type OnboardingInput, type Workspace } from "@/features/auth/schemas";
import { sessionRequest } from "@/features/auth/api";
import { ApiError } from "@/lib/api/client";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

export function OnboardingForm({ workspace }: { workspace: Workspace }) {
  const [error, setError] = useState("");
  const form = useForm<OnboardingInput>({
    resolver: zodResolver(onboardingSchema),
    defaultValues: {
      interested_field: workspace.interested_field ?? "",
      experience_level: workspace.experience_level ?? "",
      career_goal: workspace.career_goal ?? "",
      dream_companies: workspace.dream_companies ?? [],
      daily_learning_minutes: workspace.daily_learning_minutes ?? 30,
    },
  });
  const fields = [
    { name: "interested_field", label: "Field of interest", placeholder: "e.g. Machine learning" },
    { name: "experience_level", label: "Experience level", placeholder: "e.g. Final-year student" },
    { name: "career_goal", label: "Career goal", placeholder: "e.g. Become an ML engineer" },
  ] as const;
  async function submit(values: OnboardingInput) {
    setError("");
    try {
      const result = await sessionRequest<Workspace>("/api/onboarding", { method: "PATCH", body: JSON.stringify(values) });
      if (!result.onboarding_completed_at) { setError("Please complete all required fields."); return; }
      window.location.replace("/dashboard");
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) { window.location.replace("/login?reason=session"); return; }
      setError(error instanceof Error ? error.message : "Please try again.");
    }
  }
  return <form onSubmit={form.handleSubmit(submit)} noValidate className="mt-7 space-y-5">
    {fields.map(({ name, label, placeholder }) => <div key={name}><label htmlFor={name} className="mb-2 block text-sm font-medium">{label}</label><Input id={name} placeholder={placeholder} {...form.register(name)} aria-invalid={!!form.formState.errors[name]} aria-describedby={`${name}-error`} /><p id={`${name}-error`} className="mt-1 text-sm text-danger">{form.formState.errors[name]?.message}</p></div>)}
    <div><label htmlFor="dream_companies" className="mb-2 block text-sm font-medium">Dream companies <span className="font-normal text-muted">(optional)</span></label><Input id="dream_companies" defaultValue={workspace.dream_companies?.join(", ") ?? ""} onChange={event => form.setValue("dream_companies", event.target.value.split(",").map(value => value.trim()).filter(Boolean), { shouldValidate: true })} aria-invalid={!!form.formState.errors.dream_companies} aria-describedby="companies-help companies-error" /><p id="companies-help" className="mt-2 text-xs text-muted">Separate up to 10 companies with commas; up to 100 characters each.</p><p id="companies-error" className="mt-1 text-sm text-danger">{form.formState.errors.dream_companies && "Add up to 10 companies, with 1–100 characters each."}</p></div>
    <div><label htmlFor="daily_learning_minutes" className="mb-2 block text-sm font-medium">Daily learning time (minutes)</label><Input id="daily_learning_minutes" type="number" min={15} max={720} step={1} {...form.register("daily_learning_minutes", { valueAsNumber: true })} aria-invalid={!!form.formState.errors.daily_learning_minutes} aria-describedby="minutes-help minutes-error" /><p id="minutes-help" className="mt-2 text-xs text-muted">Choose a whole number from 15 to 720.</p><p id="minutes-error" className="mt-1 text-sm text-danger">{form.formState.errors.daily_learning_minutes?.message}</p></div>
    {error && <p role="alert" className="text-sm text-danger">{error}</p>}
    <Button type="submit" disabled={form.formState.isSubmitting} className="w-full">{form.formState.isSubmitting ? "Saving your profile…" : "Open my workspace"}</Button>
  </form>;
}
