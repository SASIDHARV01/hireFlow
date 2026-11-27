// Opt-in: creates one uniquely named QA account in the configured local backend.
// Run with HIREFLOW_TEST_URL=http://127.0.0.1:3101 node tests/auth-flow.integration.mjs
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { writeFileSync } from "node:fs";

const base = process.env.HIREFLOW_TEST_URL;
assert.ok(base, "Set HIREFLOW_TEST_URL to the local frontend under test.");
assert.ok(["127.0.0.1", "localhost"].includes(new URL(base).hostname), "Use a local test instance.");
const credentials = { full_name: "HireFlow QA", email: `hireflow-qa-${randomUUID()}@example.com`, password: `Qa-${randomUUID()}` };
let cookie = "";
let passed = 0;
async function call(path, method = "GET", body, extraHeaders = {}) {
  return fetch(`${base}${path}`, { method, redirect: "manual", headers: {
    Origin: base, "Content-Type": "application/json", ...(cookie ? { Cookie: cookie } : {}), ...extraHeaders,
  }, ...(body !== undefined ? { body: JSON.stringify(body) } : {}) });
}
function check(response, status, label) { assert.equal(response.status, status, label); passed++; console.log(`PASS ${label}`); }
async function redirected(response, target, label) {
  if (response.status === 307) assert.ok(response.headers.get("location").startsWith(target));
  else {
    assert.equal(response.status, 200);
    const html = await response.text();
    assert.ok(html.includes('id="__next-page-redirect"'), label);
    assert.ok(html.includes(`url=${target}`), label);
    assert.equal(html.includes("Room for your next chapter"), false);
  }
  passed++; console.log(`PASS ${label}`);
}
let response = await call("/dashboard"); await redirected(response, "/login", "anonymous dashboard redirects");
response = await call("/api/session"); check(response, 401, "anonymous session rejected");
response = await call("/api/auth/login", "POST", credentials, { Origin: "https://untrusted.example" }); check(response, 403, "cross-origin login rejected");
response = await call("/api/onboarding", "PATCH", {}); check(response, 401, "anonymous onboarding rejected");
response = await call("/api/auth/register", "POST", { ...credentials, password: "short" }); check(response, 422, "invalid registration rejected");
response = await call("/api/auth/register", "POST", credentials); check(response, 201, "real backend registration");
assert.equal((await response.json()).next, "/login?registered=1");
response = await call("/api/auth/register", "POST", credentials); check(response, 409, "duplicate registration handled");
response = await call("/api/auth/login", "POST", { ...credentials, password: "wrong-password" }); check(response, 401, "incorrect password rejected");
response = await call("/api/auth/login", "POST", credentials); check(response, 200, "real backend login");
const setCookie = response.headers.get("set-cookie");
assert.match(setCookie, /HttpOnly/i); assert.match(setCookie, /SameSite=lax/i); assert.match(setCookie, /Secure/i);
cookie = setCookie.split(";")[0];
assert.equal(JSON.stringify(await response.json()).includes("access_token"), false);
response = await call("/api/session"); check(response, 200, "current user and workspace retrieved");
const session = await response.json(); assert.equal(session.user.email, credentials.email); assert.equal(session.workspace.onboarding_completed_at, null);
response = await call("/dashboard"); await redirected(response, "/onboarding", "incomplete profile goes to onboarding");
response = await call("/onboarding"); check(response, 200, "onboarding page renders");
response = await call("/api/onboarding", "PATCH", { daily_learning_minutes: 14 }); check(response, 422, "onboarding validation enforced");
const profile = { interested_field: "Machine learning", experience_level: "Final-year student", career_goal: "Become an ML engineer", dream_companies: ["Example Company"], daily_learning_minutes: 45 };
response = await call("/api/onboarding", "PATCH", profile); check(response, 200, "real backend onboarding saved");
assert.ok((await response.json()).onboarding_completed_at);
response = await call("/api/session"); check(response, 200, "saved profile survives new request"); assert.equal((await response.json()).workspace.daily_learning_minutes, 45);
response = await call("/dashboard"); check(response, 200, "completed user reaches dashboard");
response = await call("/login"); await redirected(response, "/dashboard", "signed-in login redirects");
response = await call("/onboarding"); await redirected(response, "/dashboard", "completed onboarding redirects");
response = await call("/api/auth/logout", "POST", undefined, { Origin: "https://untrusted.example" }); check(response, 403, "cross-origin logout rejected");
response = await call("/api/auth/logout", "POST"); check(response, 200, "logout clears session"); assert.match(response.headers.get("set-cookie"), /Max-Age=0/i); cookie = "";
response = await call("/dashboard"); await redirected(response, "/login", "dashboard protected after logout");
cookie = "hireflow_session=invalid.token.value";
response = await call("/api/session"); check(response, 401, "invalid JWT rejected and cleared"); assert.match(response.headers.get("set-cookie"), /Max-Age=0/i);
console.log(`${passed} integration checks passed.`);
if (process.env.HIREFLOW_QA_CREDENTIALS_FILE) writeFileSync(process.env.HIREFLOW_QA_CREDENTIALS_FILE, JSON.stringify(credentials), { mode: 0o600 });
