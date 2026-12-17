import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { NotificationsToggle } from "./notifications-toggle";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const base = { enabled: false, configured: true, min_score: 8 };

describe("NotificationsToggle", () => {
  it("turns alerts on through the API", async () => {
    const fake = vi
      .fn()
      .mockResolvedValue({ ok: true, json: async () => ({ ...base, enabled: true }) });
    vi.stubGlobal("fetch", fake);
    render(<NotificationsToggle initial={base} />);
    fireEvent.click(screen.getByRole("button", { name: "Off" }));
    await waitFor(() => expect(screen.getByRole("button", { name: "On" })).toBeTruthy());
    expect(JSON.parse(fake.mock.calls[0][1].body)).toEqual({ enabled: true });
  });

  it("warns when no bot is configured", () => {
    render(<NotificationsToggle initial={{ ...base, configured: false }} />);
    expect(screen.getByText(/TELEGRAM_BOT_TOKEN/)).toBeTruthy();
  });

  it("shows an error and keeps the state when saving fails", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: false, status: 500 }));
    render(<NotificationsToggle initial={base} />);
    fireEvent.click(screen.getByRole("button", { name: "Off" }));
    await waitFor(() => expect(screen.getByRole("alert")).toBeTruthy());
    expect(screen.getByRole("button", { name: "Off" })).toBeTruthy();
  });
});
