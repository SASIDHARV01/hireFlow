import { getSession } from "@/lib/auth/server";
import { failure, json } from "@/lib/auth/http";
import { ApiError } from "@/lib/api/client";

export async function GET() {
  try {
    const session = await getSession();
    if (!session) throw new ApiError("Your session has ended. Please sign in again.", 401);
    return json(session);
  } catch (error) { return failure(error); }
}
