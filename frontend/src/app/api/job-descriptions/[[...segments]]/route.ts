import { cookies } from "next/headers";
import { z } from "zod";
import { backendRequest, parseResponse, SESSION_COOKIE } from "@/lib/auth/server";
import { checkOrigin, failure, json } from "@/lib/auth/http";
import { ApiError } from "@/lib/api/client";
import { jobMetadataSchema, jobTextSchema, jobUrlSchema, jobDetailSchema, jobSummarySchema, jobFileError, jobFileTypes } from "@/features/job-description/schemas";
async function handle(request: Request, context: { params: Promise<{ segments?: string[] }> }) {
 try {
  if (request.method !== "GET") checkOrigin(request);
  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!token) throw new ApiError("Please sign in.", 401);
  const parts = (await context.params).segments ?? []; const base = "/api/v1/job-descriptions";
  if (request.method === "GET") {
   if (!parts.length) return json(parseResponse(jobSummarySchema.array(), await backendRequest(base, {}, token)));
   if (parts.length === 1) return json(parseResponse(jobDetailSchema, await backendRequest(`${base}/${z.uuid().parse(parts[0])}`, {}, token)));
  }
  if (request.method === "POST" && parts.length === 1) {
   const kind = parts[0]; let body: BodyInit;
   if (kind === "text" || kind === "url") body = JSON.stringify((kind === "text" ? jobTextSchema : jobUrlSchema).parse(await request.json()));
   else if (kind === "pdf" || kind === "image") {
    const input = await request.formData(); const file = input.get("file");
    if (!(file instanceof File)) throw new ApiError("Choose a file.", 400);
    const error = jobFileError(file, kind); if (error) throw new ApiError(error, 400);
    const metadata = jobMetadataSchema.parse({ role_title: input.get("role_title") ?? "", company_name: input.get("company_name") ?? "" });
    const form = new FormData(); form.set("file", file.type ? file : new File([file], file.name, { type: jobFileTypes[file.name.split(".").pop()!.toLowerCase()] }));
    form.set("role_title", metadata.role_title); form.set("company_name", metadata.company_name); body = form;
   } else return json({ detail: "Not found." }, 404);
   return json(parseResponse(jobDetailSchema, await backendRequest(`${base}/${kind}`, { method: "POST", body }, token, 90_000)), 201);
  }
  return json({ detail: "Not found." }, 404);
 } catch (error) { return failure(error); }
}
export const GET = handle;
export const POST = handle;
