import test from "node:test";
import assert from "node:assert/strict";
import {
  chatRequestSchema,
  chatResponseSchema,
  chatSessionDetailSchema,
  coachMessageSchema,
  sourceHref,
  sourceLabel,
} from "../src/features/ai-coach/schemas.ts";

const id = "00000000-0000-4000-8000-000000000001";
const otherId = "00000000-0000-4000-8000-000000000002";

test("coach messages are trimmed and bounded", () => {
  assert.equal(coachMessageSchema.parse({ message: "  Help me  " }).message, "Help me");
  assert.equal(coachMessageSchema.safeParse({ message: "   " }).success, false);
  assert.equal(coachMessageSchema.safeParse({ message: "a" }).success, false);
  assert.equal(coachMessageSchema.safeParse({ message: "a".repeat(5001) }).success, false);
});

test("chat requests require a UUID or an explicit new session", () => {
  assert.equal(chatRequestSchema.safeParse({ message: "Help me", session_id: null }).success, true);
  assert.equal(chatRequestSchema.safeParse({ message: "Help me", session_id: id }).success, true);
  assert.equal(chatRequestSchema.safeParse({ message: "Help me", session_id: "current" }).success, false);
});

test("grounded responses preserve nullable backend source fields", () => {
  const response = {
    session_id: id,
    response: "Prioritize SQL practice.",
    sources: [{ document_id: null, document_type: null, score: null, text: null }],
  };
  assert.deepEqual(chatResponseSchema.parse(response), response);
  assert.equal(chatResponseSchema.safeParse({ ...response, response: "" }).success, false);
});

test("saved conversations allow only user and assistant roles", () => {
  const detail = {
    id,
    title: null,
    created_at: "2026-10-07T00:00:00Z",
    updated_at: "2026-10-07T00:00:01Z",
    messages: [
      { id, role: "user", content: "Question", created_at: "2026-10-07T00:00:00Z" },
      { id: otherId, role: "assistant", content: "Answer", created_at: "2026-10-07T00:00:01Z" },
    ],
  };
  assert.deepEqual(chatSessionDetailSchema.parse(detail).messages.map(message => message.role), ["user", "assistant"]);
  assert.equal(chatSessionDetailSchema.safeParse({ ...detail, messages: [{ ...detail.messages[0], role: "system" }] }).success, false);
});

test("source labels and links map only supported workspace records", () => {
  assert.equal(sourceLabel("job_description"), "Job description");
  assert.equal(sourceLabel("custom_context"), "custom context");
  assert.equal(sourceLabel(null), "Workspace context");
  assert.equal(sourceHref({ document_id: id, document_type: "analysis", score: 0.5, text: "Evidence" }), `/analyses/${id}`);
  assert.equal(sourceHref({ document_id: null, document_type: "analysis", score: null, text: null }), null);
  assert.equal(sourceHref({ document_id: id, document_type: "unknown", score: null, text: null }), null);
});
