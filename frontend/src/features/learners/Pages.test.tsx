import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { LearnerSetup } from "./Pages";

describe("learner setup form", () => {
  it("requires parent consent before creating a learner", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockResolvedValueOnce(new Response(JSON.stringify({ id: "l1", display_name: "Tomi", class_level: "P4", curriculum_version_id: "c1", status: "pending_consent", created_at: "2026-01-01T00:00:00Z" }), { status: 201, headers: { "Content-Type": "application/json" } })).mockResolvedValueOnce(new Response(JSON.stringify({ id: "co1", notice_version: "parent-notice-v1", consent_scope: "learning_and_progress", granted_at: "2026-01-01T00:00:00Z", withdrawn_at: null }), { status: 201, headers: { "Content-Type": "application/json" } }));
    render(<MemoryRouter><LearnerSetup /></MemoryRouter>);
    const create = screen.getByRole("button", { name: "Create learner space" });
    expect(create).toBeDisabled();
    fireEvent.change(screen.getByLabelText("What should we call the learner?"), { target: { value: "Tomi" } });
    fireEvent.click(screen.getByRole("checkbox"));
    expect(create).toBeEnabled();
    fireEvent.click(create);
    await waitFor(() => expect(fetchSpy).toHaveBeenCalledTimes(2));
    expect(fetchSpy.mock.calls[1]?.[0]).toContain("/learners/l1/consents");
  });
});
