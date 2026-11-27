import { test } from "node:test";
import assert from "node:assert/strict";
import { registerSchema, loginSchema, onboardingSchema } from "../src/features/auth/schemas.ts";

const profile = { interested_field: "Machine learning", experience_level: "Student", career_goal: "Become an engineer", dream_companies: [], daily_learning_minutes: 30 };
test("registration validates exact name and password boundaries", () => {
  const valid = { full_name: "QA User", email: "qa@example.com", password: "example-password" };
  assert.equal(registerSchema.safeParse(valid).success, true);
  for (const changes of [{ full_name: " " }, { full_name: "x".repeat(101) }, { password: "short" }, { password: "x".repeat(129) }, { email: "invalid" }]) {
    assert.equal(registerSchema.safeParse({ ...valid, ...changes }).success, false);
  }
  assert.equal(registerSchema.parse({ ...valid, full_name: "  QA User  " }).full_name, "QA User");
});
test("login accepts existing credentials without imposing registration password rules", () => {
  assert.equal(loginSchema.safeParse({ email: "qa@example.com", password: "short" }).success, true);
  assert.equal(loginSchema.safeParse({ email: "qa@example.com", password: "" }).success, false);
});
test("onboarding matches backend bounds and rejects whitespace-only fields", () => {
  assert.equal(onboardingSchema.safeParse(profile).success, true);
  for (const daily_learning_minutes of [14, 721, 15.5, NaN]) {
    assert.equal(onboardingSchema.safeParse({ ...profile, daily_learning_minutes }).success, false);
  }
  for (const daily_learning_minutes of [15, 720]) {
    assert.equal(onboardingSchema.safeParse({ ...profile, daily_learning_minutes }).success, true);
  }
  assert.equal(onboardingSchema.safeParse({ ...profile, interested_field: "  " }).success, false);
  assert.equal(onboardingSchema.safeParse({ ...profile, dream_companies: Array(11).fill("Company") }).success, false);
  assert.equal(onboardingSchema.safeParse({ ...profile, dream_companies: ["x".repeat(101)] }).success, false);
});
