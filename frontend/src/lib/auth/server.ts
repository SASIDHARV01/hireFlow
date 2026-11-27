import "server-only";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { cache } from "react";
import type { ZodType } from "zod";
import { ApiError } from "@/lib/api/client";
import { userSchema, workspaceSchema } from "@/features/auth/schemas";

export const SESSION_COOKIE = "hireflow_session";
export const cookieOptions = {
  httpOnly: true, sameSite: "lax" as const, path: "/",
  secure: process.env.NODE_ENV === "production",
};

export async function backendRequest(path: string, options: RequestInit = {}, token?: string, timeoutMs = 10_000) {
  const base = (process.env.API_BACKEND_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");
  const headers = new Headers(options.headers);
  headers.set("Accept", "application/json");
  if (typeof options.body === "string") headers.set("Content-Type", "application/json");
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const response = await fetch(`${base}${path}`, {
    ...options, headers, cache: "no-store", signal: options.signal ? AbortSignal.any([options.signal, AbortSignal.timeout(timeoutMs)]) : AbortSignal.timeout(timeoutMs),
  });
  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = payload && typeof payload === "object" && "detail" in payload ? payload.detail : undefined;
    if (response.status >= 500) throw new ApiError("Your workspace is temporarily unavailable. Please try again.", response.status);
    throw new ApiError(typeof detail === "string" ? detail : "Please check your details and try again.", response.status, detail);
  }
  return payload;
}

export function parseResponse<T>(schema: ZodType<T>, payload: unknown): T {
  const result = schema.safeParse(payload);
  if (!result.success) throw new ApiError("The workspace returned an unexpected response. Please try again.", 502);
  return result.data;
}

export const getSession = cache(async () => {
  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!token) return null;
  try {
    const user = parseResponse(userSchema, await backendRequest("/api/v1/auth/me", {}, token));
    const workspace = parseResponse(workspaceSchema, await backendRequest("/api/v1/workspace", {}, token));
    return { user, workspace };
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) return null;
    throw error;
  }
});

export async function requireSession(completed = true) {
  const session = await getSession();
  if (!session) redirect("/login?reason=session");
  if (completed && !session.workspace.onboarding_completed_at) redirect("/onboarding");
  return session;
}
