import "server-only";
import { NextResponse } from "next/server";
import { ZodError } from "zod";
import { ApiError } from "@/lib/api/client";
import { SESSION_COOKIE, cookieOptions } from "@/lib/auth/server";

export function json(data: unknown, status = 200) {
  return NextResponse.json(data, { status, headers: { "Cache-Control": "no-store" } });
}
export function checkOrigin(request: Request) {
  // Require browser same-origin POST/PATCH, including login and logout.
  const origin = request.headers.get("origin");
  const expectedOrigin = process.env.APP_ORIGIN || `${new URL(request.url).protocol}//${request.headers.get("host")}`;
  if (origin !== expectedOrigin) throw new ApiError("Request origin is not allowed.", 403);
}
export function failure(error: unknown) {
  const status = error instanceof ApiError ? error.status : error instanceof ZodError || error instanceof SyntaxError ? 422 : 503;
  const detail = error instanceof ApiError ? error.detail ?? error.message
    : error instanceof ZodError ? error.issues.map(issue => ({ loc: ["body", ...issue.path], msg: issue.message }))
    : status === 422 ? "Invalid request data." : "We could not reach your workspace. Please try again.";
  const response = json({ detail }, status);
  if (status === 401) response.cookies.set(SESSION_COOKIE, "", { ...cookieOptions, maxAge: 0 });
  return response;
}
