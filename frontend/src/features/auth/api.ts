import { ApiError } from "@/lib/api/client";

/** Same-origin session API. The bearer token never enters browser JavaScript. */
export async function sessionRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, {
      ...options, cache: "no-store", credentials: "same-origin",
      headers: (() => {
        const headers = new Headers(options.headers);
        if (typeof options.body === "string" && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
        return headers;
      })(),
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    throw new ApiError("We could not reach HireFlow. Check your connection and try again.", 503);
  }
  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = payload?.detail;
    const message = typeof detail === "string" ? detail : Array.isArray(detail)
      ? detail.map((item: { msg: string }) => item.msg).join(" ") : "Something went wrong. Please try again.";
    throw new ApiError(message, response.status, detail);
  }
  return (response.status === 204 ? undefined : payload) as T;
}
