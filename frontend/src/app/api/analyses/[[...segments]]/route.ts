import { cookies } from "next/headers";
import { z } from "zod";
import { backendRequest, parseResponse, SESSION_COOKIE } from "@/lib/auth/server";
import { checkOrigin, failure, json } from "@/lib/auth/http";
import { ApiError } from "@/lib/api/client";
import { analysisSchema, analysisCreateSchema } from "@/features/analysis/schemas";
async function handle(request: Request, context: { params: Promise<{ segments?: string[] }> }) {
 try {
  if (request.method !== "GET") checkOrigin(request);
  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!token) throw new ApiError("Please sign in.", 401);
  const parts = (await context.params).segments ?? []; const base = "/api/v1/analyses";
  if (!parts.length && request.method === "GET") return json(parseResponse(analysisSchema.array(), await backendRequest(base, {}, token)));
  if (parts.length === 1 && request.method === "GET") return json(parseResponse(analysisSchema, await backendRequest(`${base}/${z.uuid().parse(parts[0])}`, {}, token)));
  if (!parts.length && request.method === "POST") {
   const body = analysisCreateSchema.parse(await request.json());
   return json(parseResponse(analysisSchema, await backendRequest(base, { method: "POST", body: JSON.stringify(body) }, token, 120_000)), 201);
  }
  return json({ detail: "Not found." }, 404);
 } catch (error) { return failure(error); }
}
export const GET = handle;
export const POST = handle;
