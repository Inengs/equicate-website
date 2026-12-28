import { expect, test } from "@playwright/test";

test("parent signs in and creates a learner with consent", async ({ page }) => {
  await page.route("**/api/v1/auth/me", (route) => route.fulfill({ status: 401, contentType: "application/json", body: JSON.stringify({ error: { code: "authentication_required", message: "Sign in to continue." } }) }));
  await page.route("**/api/v1/auth/login", (route) => route.fulfill({ status: 200, contentType: "application/json", headers: { "set-cookie": "equicate_csrf=csrf-test; Path=/; SameSite=Strict" }, body: JSON.stringify({ id: "parent-1", email: "parent@example.com", email_verified_at: "2026-01-01T00:00:00Z", created_at: "2026-01-01T00:00:00Z" }) }));
  await page.route("**/api/v1/learners", async (route) => {
    if (route.request().method() === "POST") return route.fulfill({ status: 201, contentType: "application/json", body: JSON.stringify({ id: "learner-1", display_name: "Tomi", class_level: "P4", curriculum_version_id: "curriculum-1", status: "pending_consent", created_at: "2026-01-01T00:00:00Z" }) });
    return route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify([]) });
  });
  await page.route("**/api/v1/learners/learner-1/consents", (route) => route.fulfill({ status: 201, contentType: "application/json", body: JSON.stringify({ id: "consent-1", notice_version: "parent-notice-v1", consent_scope: "learning_and_progress", granted_at: "2026-01-01T00:00:00Z", withdrawn_at: null }) }));

  await page.goto("/sign-in");
  await page.getByLabel("Parent email").fill("parent@example.com");
  await page.getByLabel("Password").fill("long-safe-test-password");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", { name: /welcome/i })).toBeVisible();
  await page.getByRole("link", { name: /add a learner/i }).click();
  await page.getByLabel("What should we call the learner?").fill("Tomi");
  await page.getByLabel("I’m the parent or guardian, and I agree to this learner using Equicate.").check();
  await page.getByRole("button", { name: "Create learner space" }).click();
  await expect(page.getByRole("heading", { name: /welcome/i })).toBeVisible();
});
