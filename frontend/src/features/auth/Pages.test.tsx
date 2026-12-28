import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import { SignIn, SignUp } from "./Pages";

describe("parent authentication forms", () => {
  afterEach(() => vi.restoreAllMocks());

  it("shows accessible signup fields and success after account creation", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response(JSON.stringify({ id: "p1", email: "parent@example.com", email_verified_at: null, created_at: "2026-01-01T00:00:00Z" }), { status: 201, headers: { "Content-Type": "application/json" } }));
    render(<MemoryRouter><SignUp /></MemoryRouter>);
    fireEvent.change(screen.getByLabelText("Parent email"), { target: { value: "parent@example.com" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "long-safe-test-password" } });
    fireEvent.click(screen.getByRole("button", { name: "Create account" }));
    await waitFor(() => expect(screen.getByRole("status")).toHaveTextContent("Verification email sent"));
  });

  it("surfaces sign in errors from the typed API client", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(new Response(JSON.stringify({ error: { code: "invalid_credentials", message: "Email or password is incorrect." } }), { status: 401, headers: { "Content-Type": "application/json" } }));
    render(<MemoryRouter><SignIn onSignedIn={vi.fn()} /></MemoryRouter>);
    fireEvent.change(screen.getByLabelText("Parent email"), { target: { value: "parent@example.com" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "long-safe-test-password" } });
    fireEvent.click(screen.getByRole("button", { name: "Sign in" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Email or password is incorrect.");
  });
});
