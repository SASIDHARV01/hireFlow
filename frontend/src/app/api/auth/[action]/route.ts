import { cookies } from "next/headers";
import { loginSchema, registerSchema, tokenSchema } from "@/features/auth/schemas";
import { backendRequest, parseResponse, SESSION_COOKIE, cookieOptions } from "@/lib/auth/server";
import { checkOrigin, failure, json } from "@/lib/auth/http";

export async function POST(request: Request, context: { params: Promise<{ action: string }> }) {
  try {
    checkOrigin(request);
    const { action } = await context.params;
    if (action === "logout") {
      const response = json({ ok: true });
      response.cookies.set(SESSION_COOKIE, "", { ...cookieOptions, maxAge: 0 });
      return response;
    }
    if (action !== "login" && action !== "register") return json({ detail: "Not found." }, 404);
    const input = (action === "register" ? registerSchema : loginSchema).parse(await request.json());
    if (action === "register") {
      await backendRequest("/api/v1/auth/register", { method: "POST", body: JSON.stringify(input) });
      // Registration creates a user, not a token. Ask the user to sign in explicitly.
      return json({ next: "/login?registered=1" }, 201);
    }
    const token = parseResponse(tokenSchema, await backendRequest("/api/v1/auth/login", {
      method: "POST", body: JSON.stringify(input),
    }));
    (await cookies()).set(SESSION_COOKIE, token.access_token, cookieOptions);
    return json({ next: "/dashboard" });
  } catch (error) { return failure(error); }
}
