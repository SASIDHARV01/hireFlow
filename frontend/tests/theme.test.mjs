import { test } from "node:test";
import assert from "node:assert/strict";
import { isTheme, nextTheme, resolveTheme, THEME_STORAGE_KEY, themeInitializerScript } from "../src/lib/theme.ts";

test("theme selection accepts only supported saved values", () => {
  assert.equal(isTheme("light"), true);
  assert.equal(isTheme("dark"), true);
  assert.equal(isTheme("sepia"), false);
  assert.equal(resolveTheme("dark", false), "dark");
  assert.equal(resolveTheme(null, true), "dark");
  assert.equal(resolveTheme("unknown", false), "light");
});

test("theme toggle always switches to the opposite palette", () => {
  assert.equal(nextTheme("light"), "dark");
  assert.equal(nextTheme("dark"), "light");
});

test("the pre-paint initializer uses the shared persistence key", () => {
  assert.equal(THEME_STORAGE_KEY, "hireflow-theme");
  assert.match(themeInitializerScript, new RegExp(THEME_STORAGE_KEY));
  assert.match(themeInitializerScript, /prefers-color-scheme: dark/);
});
