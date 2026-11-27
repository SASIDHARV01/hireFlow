"use client";

import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { registerSchema, type RegisterInput } from "@/features/auth/schemas";
import { sessionRequest } from "@/features/auth/api";
import { SystemPanel } from "@/components/ui/system-panel";
import { TerminalLabel } from "@/components/ui/terminal-label";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { z } from "zod";

const signInFormSchema = registerSchema.extend({ full_name: z.string(), password: z.string().min(1, "Enter your password.") });

export function AuthForm({ mode, notice }: { mode: "login" | "register"; notice?: string }) {
  const isRegister = mode === "register";
  const [error, setError] = useState("");
  const form = useForm<RegisterInput>({
    resolver: zodResolver(isRegister ? registerSchema : signInFormSchema),
    defaultValues: { full_name: "", email: "", password: "" },
  });
  async function submit(values: RegisterInput) {
    setError("");
    try {
      const result = await sessionRequest<{ next: string }>(`/api/auth/${mode}`, {
        method: "POST", body: JSON.stringify(isRegister ? values : { email: values.email, password: values.password }),
      });
      // Full navigation drops all cached data from any previous account.
      window.location.assign(result.next);
    } catch (error) { setError(error instanceof Error ? error.message : "Please try again."); }
  }
  return <SystemPanel className="mx-auto w-full max-w-lg bg-background">
    <TerminalLabel>{isRegister ? "Your next chapter" : "Welcome back"}</TerminalLabel>
    <h1 className="mt-3 text-3xl font-semibold">{isRegister ? "Create your account" : "Sign in to HireFlow"}</h1>
    <p className="mt-3 text-sm leading-6 text-muted">{isRegister ? "Start with your account. Then make the workspace yours." : "Pick up where you left off."}</p>
    {notice && <p role="status" className="mt-5 rounded-lg bg-surface p-3 text-sm">{notice}</p>}
    <form onSubmit={form.handleSubmit(submit)} noValidate className="mt-6 space-y-5">
      {isRegister && <div><label htmlFor="full_name" className="mb-2 block text-sm font-medium">Full name</label><Input id="full_name" autoComplete="name" {...form.register("full_name")} aria-invalid={!!form.formState.errors.full_name} aria-describedby="full_name-error" /><p id="full_name-error" className="mt-1 text-sm text-danger">{form.formState.errors.full_name?.message}</p></div>}
      <div><label htmlFor="email" className="mb-2 block text-sm font-medium">Email address</label><Input id="email" type="email" autoComplete="email" {...form.register("email")} aria-invalid={!!form.formState.errors.email} aria-describedby="email-error" /><p id="email-error" className="mt-1 text-sm text-danger">{form.formState.errors.email?.message}</p></div>
      <div><label htmlFor="password" className="mb-2 block text-sm font-medium">Password</label><Input id="password" type="password" autoComplete={isRegister ? "new-password" : "current-password"} {...form.register("password")} aria-invalid={!!form.formState.errors.password} aria-describedby="password-help password-error" />{isRegister && <p id="password-help" className="mt-2 text-xs text-muted">Use 8–128 characters.</p>}<p id="password-error" className="mt-1 text-sm text-danger">{form.formState.errors.password?.message}</p></div>
      {error && <p role="alert" className="rounded-lg border border-danger p-3 text-sm text-danger">{error}</p>}
      <Button type="submit" disabled={form.formState.isSubmitting} className="w-full">{form.formState.isSubmitting ? "Please wait…" : isRegister ? "Create account" : "Sign in"}</Button>
    </form>
    <p className="mt-6 text-sm text-muted">{isRegister ? "Already have an account?" : "New to HireFlow?"} <Link className="font-medium text-primary underline" href={isRegister ? "/login" : "/register"}>{isRegister ? "Sign in" : "Create an account"}</Link></p>
  </SystemPanel>;
}
