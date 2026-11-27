import { cookies } from "next/headers";
import { onboardingSchema, workspaceSchema } from "@/features/auth/schemas";
import { backendRequest, parseResponse, SESSION_COOKIE } from "@/lib/auth/server";
import { checkOrigin, failure, json } from "@/lib/auth/http";
import { ApiError } from "@/lib/api/client";

export async function PATCH(request: Request) {
  try {
    checkOrigin(request);
    const token = (await cookies()).get(SESSION_COOKIE)?.value;
    if (!token) throw new ApiError("Please sign in again.", 401);
    const input = onboardingSchema.parse(await request.json());
    const workspace = parseResponse(workspaceSchema, await backendRequest("/api/v1/workspace/onboarding", {
      method: "PATCH", body: JSON.stringify(input),
    }, token));
    return json(workspace);
  } catch (error) { return failure(error); }
}
