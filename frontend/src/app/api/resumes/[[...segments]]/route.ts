import { cookies } from "next/headers";
import { z } from "zod";
import { backendRequest, parseResponse, SESSION_COOKIE } from "@/lib/auth/server";
import { checkOrigin, failure, json } from "@/lib/auth/http";
import { ApiError } from "@/lib/api/client";
import { resumeSchema, resumeDetailSchema, jobSummarySchema, generationSchema, improvementSchema, comparisonSchema, uploadError } from "@/features/resume/schemas";

type Context = { params: Promise<{ segments?: string[] }> };
async function handle(request: Request, context: Context) {
  try {
    const method = request.method;
    if (method !== "GET") checkOrigin(request);
    const token = (await cookies()).get(SESSION_COOKIE)?.value;
    if (!token) throw new ApiError("Please sign in to manage your resumes.", 401);
    const parts = (await context.params).segments ?? [];
    const base = "/api/v1/resumes";
    if (!parts.length && method === "GET") return json(parseResponse(resumeSchema.array(), await backendRequest(base, {}, token)));
    if (!parts.length && method === "POST") {
      const form = await request.formData();
      const file = form.get("file");
      if (!(file instanceof File)) throw new ApiError("Choose a resume to upload.", 400);
      const error = uploadError(file);
      if (error) throw new ApiError(error, 400);
      const upload = new FormData();
      const type = file.name.toLowerCase().endsWith(".pdf") ? "application/pdf" : "application/vnd.openxmlformats-officedocument.wordprocessingml.document";
      upload.set("file", file.type ? file : new File([file], file.name, { type }));
      return json(parseResponse(resumeSchema, await backendRequest(base, { method, body: upload }, token, 90_000)), 201);
    }
    if (parts.length === 1 && parts[0] === "job-descriptions" && method === "GET") {
      return json(parseResponse(jobSummarySchema.array(), await backendRequest("/api/v1/job-descriptions", {}, token)));
    }
    if (!parts.length) return json({ detail: "Method not allowed." }, 405);
    const id = z.uuid().parse(parts[0]);
    const path = `${base}/${id}`;
    if (parts.length === 1 && method === "GET") return json(parseResponse(resumeDetailSchema, await backendRequest(path, {}, token)));
    if (parts.length === 1 && method === "DELETE") {
      await backendRequest(path, { method }, token, 90_000);
      return new Response(null, { status: 204, headers: { "Cache-Control": "no-store" } });
    }
    if (parts.length === 2 && parts[1] === "active" && method === "PATCH") return json(parseResponse(resumeSchema, await backendRequest(`${path}/active`, { method }, token)));
    if (parts.length === 2 && ["improve", "generate-improved-version"].includes(parts[1]) && method === "POST") {
      const body = generationSchema.parse(await request.json());
      const payload = await backendRequest(`${path}/${parts[1]}`, { method, body: JSON.stringify(body) }, token, 90_000);
      return parts[1] === "improve" ? json(parseResponse(improvementSchema, payload)) : json(parseResponse(resumeSchema, payload), 201);
    }
    if (parts.length === 3 && parts[1] === "compare" && method === "GET") {
      const other = z.uuid().parse(parts[2]);
      if (id === other) throw new ApiError("Choose two different resume versions.", 400);
      return json(parseResponse(comparisonSchema, await backendRequest(`${path}/compare/${other}`, {}, token)));
    }
    return json({ detail: "Not found." }, 404);
  } catch (error) { return failure(error); }
}
export const GET = handle;
export const POST = handle;
export const PATCH = handle;
export const DELETE = handle;
