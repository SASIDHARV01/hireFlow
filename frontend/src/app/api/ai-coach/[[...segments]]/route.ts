import { cookies } from "next/headers";
import { z } from "zod";
import { backendRequest, parseResponse, SESSION_COOKIE } from "@/lib/auth/server";
import { checkOrigin, failure, json } from "@/lib/auth/http";
import { ApiError } from "@/lib/api/client";
import {
  chatRequestSchema,
  chatResponseSchema,
  chatSessionDetailSchema,
  chatSessionSummarySchema,
} from "@/features/ai-coach/schemas";

async function handle(
  request: Request,
  context: { params: Promise<{ segments?: string[] }> },
) {
  try {
    if (request.method !== "GET") checkOrigin(request);
    const token = (await cookies()).get(SESSION_COOKIE)?.value;
    if (!token) throw new ApiError("Please sign in.", 401);

    const parts = (await context.params).segments ?? [];
    const base = "/api/v1/ai-coach";

    if (request.method === "GET" && parts.length === 1 && parts[0] === "sessions") {
      return json(parseResponse(
        chatSessionSummarySchema.array(),
        await backendRequest(`${base}/sessions`, {}, token),
      ));
    }

    if (request.method === "GET" && parts.length === 2 && parts[0] === "sessions") {
      const sessionId = z.uuid().parse(parts[1]);
      return json(parseResponse(
        chatSessionDetailSchema,
        await backendRequest(`${base}/sessions/${sessionId}`, {}, token),
      ));
    }

    if (request.method === "DELETE" && parts.length === 2 && parts[0] === "sessions") {
      const sessionId = z.uuid().parse(parts[1]);
      await backendRequest(`${base}/sessions/${sessionId}`, { method: "DELETE" }, token, 30_000);
      return new Response(null, {
        status: 204,
        headers: { "Cache-Control": "no-store" },
      });
    }

    if (request.method === "POST" && parts.length === 1 && parts[0] === "chat") {
      const body = chatRequestSchema.parse(await request.json());
      return json(parseResponse(
        chatResponseSchema,
        await backendRequest(`${base}/chat`, {
          method: "POST",
          body: JSON.stringify(body),
        }, token, 120_000),
      ));
    }

    return json({ detail: "Not found." }, 404);
  } catch (error) {
    return failure(error);
  }
}

export const GET = handle;
export const POST = handle;
export const DELETE = handle;
