import { cookies } from "next/headers";
import { z } from "zod";
import { backendRequest, parseResponse, SESSION_COOKIE } from "@/lib/auth/server";
import { checkOrigin, failure, json } from "@/lib/auth/http";
import { ApiError } from "@/lib/api/client";
import { roadmapSchema, roadmapItemSchema, statusUpdateSchema } from "@/features/roadmap/schemas";
async function handle(request: Request, context: { params: Promise<{ segments?: string[] }> }) {
 try {
  if (request.method !== "GET") checkOrigin(request);
  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!token) throw new ApiError("Please sign in.", 401);
  const parts = (await context.params).segments ?? []; const base = "/api/v1/roadmaps";
  if (request.method === "GET" && !parts.length) return json(parseResponse(roadmapSchema.array(), await backendRequest(base, {}, token)));
  if (request.method === "GET" && parts.length === 1) return json(parseResponse(roadmapSchema, await backendRequest(`${base}/${z.uuid().parse(parts[0])}`, {}, token)));
  if (request.method === "POST" && parts.length === 2 && parts[0] === "from-analysis") {
   const id = z.uuid().parse(parts[1]);
   return json(parseResponse(roadmapSchema, await backendRequest(`${base}/from-analysis/${id}`, { method: "POST" }, token, 90_000)), 201);
  }
  if (request.method === "PATCH" && parts.length === 3 && parts[1] === "items") {
   const id = z.uuid().parse(parts[0]); const itemId = z.uuid().parse(parts[2]); const body = statusUpdateSchema.parse(await request.json());
   return json(parseResponse(roadmapItemSchema, await backendRequest(`${base}/${id}/items/${itemId}`, { method: "PATCH", body: JSON.stringify(body) }, token, 90_000)));
  }
  return json({ detail: "Not found." }, 404);
 } catch (error) { return failure(error); }
}
export const GET = handle;
export const POST = handle;
export const PATCH = handle;
