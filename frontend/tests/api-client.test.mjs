import { test, afterEach } from "node:test";
import assert from "node:assert/strict";
import { apiFetch, ApiError } from "../src/lib/api/client.ts";

const originalFetch = globalThis.fetch;
const originalBase = process.env.NEXT_PUBLIC_API_BASE_URL;
afterEach(() => {
  globalThis.fetch = originalFetch;
  if (originalBase === undefined) delete process.env.NEXT_PUBLIC_API_BASE_URL;
  else process.env.NEXT_PUBLIC_API_BASE_URL = originalBase;
});

test("uses the same-origin proxy and preserves Headers, token and abort signal", async () => {
  delete process.env.NEXT_PUBLIC_API_BASE_URL;
  const controller = new AbortController();
  globalThis.fetch = async (url, options) => {
    assert.equal(url, "/backend/api/v1/auth/me");
    assert.equal(options.headers.get("X-Trace"), "test");
    assert.equal(options.headers.get("Authorization"), "Bearer example");
    assert.equal(options.headers.has("Content-Type"), false);
    assert.equal(options.signal, controller.signal);
    assert.equal(options.cache, "no-store");
    return Response.json({ id: "sample" });
  };
  assert.deepEqual(await apiFetch("/api/v1/auth/me", { token: "example", headers: new Headers({ "X-Trace": "test" }), signal: controller.signal }), { id: "sample" });
});

test("normalizes base URL and sends JSON with tuple headers", async () => {
  process.env.NEXT_PUBLIC_API_BASE_URL = "http://localhost:8000/";
  globalThis.fetch = async (url, options) => {
    assert.equal(url, "http://localhost:8000/api/v1/auth/login");
    assert.equal(options.headers.get("Content-Type"), "application/json");
    assert.equal(options.headers.get("X-Trace"), "tuple");
    assert.equal(options.body, '{"email":"test@example.com"}');
    return Response.json({ access_token: "example" });
  };
  await apiFetch("/api/v1/auth/login", { method: "POST", body: '{"email":"test@example.com"}', headers: [["X-Trace", "tuple"]] });
});

test("leaves multipart boundary to fetch and accepts 204", async () => {
  const form = new FormData(); form.append("file", new Blob(["resume"]), "resume.pdf");
  globalThis.fetch = async (_, options) => {
    assert.equal(options.body, form);
    assert.equal(options.headers.has("Content-Type"), false);
    return new Response(null, { status: 204 });
  };
  assert.equal(await apiFetch("/upload", { method: "POST", body: form }), undefined);
});

test("preserves HTTP status and string detail", async () => {
  globalThis.fetch = async () => Response.json({ detail: "Invalid email or password." }, { status: 401 });
  await assert.rejects(apiFetch("/api/v1/auth/login"), error => error instanceof ApiError && error.status === 401 && error.message === "Invalid email or password.");
});

test("formats FastAPI validation details while retaining structured errors", async () => {
  const detail = [{ loc: ["body", "email"], msg: "Invalid email" }];
  globalThis.fetch = async () => Response.json({ detail }, { status: 422 });
  await assert.rejects(apiFetch("/api/v1/auth/register"), error => {
    assert.equal(error.status, 422); assert.equal(error.message, "email: Invalid email"); assert.deepEqual(error.detail, detail); return true;
  });
});

test("handles non-JSON failures", async () => {
  globalThis.fetch = async () => new Response("Bad gateway", { status: 502 });
  await assert.rejects(apiFetch("/health"), { message: "Request failed with status 502", status: 502 });
});

test("propagates network failures and cancellation", async () => {
  const error = new DOMException("Aborted", "AbortError");
  globalThis.fetch = async () => { throw error; };
  await assert.rejects(apiFetch("/health"), error);
});

test("rejects absolute URLs", async () => {
  await assert.rejects(apiFetch("https://example.com"), /single slash/);
  await assert.rejects(apiFetch("//example.com"), /single slash/);
});
