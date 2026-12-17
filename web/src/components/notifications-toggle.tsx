"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { saveNotificationsEnabled } from "@/lib/api";
import type { NotificationSettings } from "@/lib/types";

/** Switch for Telegram alerts. The bot token and chat id live in the backend env. */
export function NotificationsToggle({ initial }: { initial: NotificationSettings }) {
  const [settings, setSettings] = useState(initial);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);

  async function toggle() {
    setBusy(true);
    setError(false);
    try {
      setSettings(await saveNotificationsEnabled(!settings.enabled));
    } catch {
      setError(true);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-3 rounded-lg border border-slate-200 p-4 text-sm">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="font-medium">Telegram alerts</p>
          <p className="text-slate-600">
            Message me when a job scores {settings.min_score} or more and has no high red flag.
          </p>
        </div>
        <Button
          type="button"
          size="sm"
          variant={settings.enabled ? "default" : "outline"}
          aria-pressed={settings.enabled}
          disabled={busy}
          onClick={toggle}
        >
          {settings.enabled ? "On" : "Off"}
        </Button>
      </div>
      {!settings.configured && (
        <p className="rounded-md bg-amber-50 p-2 text-amber-900">
          No bot yet: set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in the backend .env.
        </p>
      )}
      {error && (
        <p role="alert" className="text-red-700">
          Could not save. Is the backend running?
        </p>
      )}
    </div>
  );
}
