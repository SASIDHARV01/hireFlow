import { cookies } from "next/headers";
import { dashboardSchema } from "@/features/dashboard/schemas";
import { backendRequest, parseResponse, SESSION_COOKIE } from "@/lib/auth/server";
import { failure, json } from "@/lib/auth/http";
import { ApiError } from "@/lib/api/client";

export async function GET() {
  try {
    const token = (await cookies()).get(SESSION_COOKIE)?.value;
    if (!token) throw new ApiError("Please sign in to view your dashboard.", 401);
    const summary = parseResponse(dashboardSchema, await backendRequest("/api/v1/dashboard", {}, token));
    return json(summary);
  } catch (error) {
    return failure(error);
  }
}
