export class ApiError extends Error {
  readonly status: number;
  readonly detail: unknown;

  constructor(message: string, status: number, detail?: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

type ApiOptions = RequestInit & { token?: string | null };

function errorMessage(detail: unknown, status: number): string {
  if (typeof detail === "string") return detail;
  // FastAPI returns an array for request validation errors.
  if (Array.isArray(detail)) {
    const messages = detail.flatMap((item: unknown) => {
      if (typeof item !== "object" || item === null || !("msg" in item) || typeof item.msg !== "string") return [];
      const location = "loc" in item && Array.isArray(item.loc)
        ? item.loc.filter((part: unknown) => part !== "body").join(".") : "";
      return [location ? `${location}: ${item.msg}` : item.msg];
    });
    if (messages.length) return messages.join("; ");
  }
  return `Request failed with status ${status}`;
}

/** Paths match FastAPI exactly, e.g. /api/v1/auth/me. JSON bodies must be stringified. */
export async function apiFetch<T>(path: string, options: ApiOptions = {}): Promise<T> {
  if (!path.startsWith("/") || path.startsWith("//")) {
    throw new Error("API paths must begin with a single slash.");
  }
  const baseUrl = (process.env.NEXT_PUBLIC_API_BASE_URL || "/backend").replace(/\/+$/, "");
  const { token, headers: suppliedHeaders, ...requestOptions } = options;
  const headers = new Headers(suppliedHeaders);
  if (!headers.has("Accept")) headers.set("Accept", "application/json");
  if (typeof requestOptions.body === "string" && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const response = await fetch(`${baseUrl}${path}`, {
    cache: "no-store",
    ...requestOptions,
    headers,
  });
  if (!response.ok) {
    const payload: unknown = await response.json().catch(() => null);
    const detail = typeof payload === "object" && payload !== null && "detail" in payload ? payload.detail : undefined;
    throw new ApiError(errorMessage(detail, response.status), response.status, detail);
  }
  if (response.status === 204 || requestOptions.method?.toUpperCase() === "HEAD") return undefined as T;
  return response.json() as Promise<T>;
}
