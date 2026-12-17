import { NotificationsToggle } from "@/components/notifications-toggle";
import { fetchNotificationSettings } from "@/lib/api";
import type { NotificationSettings } from "@/lib/types";

export default async function Settings() {
  let settings: NotificationSettings | null = null;
  try {
    settings = await fetchNotificationSettings();
  } catch {
    // Rendered as the error message below.
  }

  return (
    <div className="max-w-2xl space-y-6">
      <h1 className="text-xl font-semibold">Settings</h1>
      {settings ? (
        <NotificationsToggle initial={settings} />
      ) : (
        <p className="rounded-md bg-red-50 p-3 text-sm text-red-800">
          Could not reach the GigPilot API. Is the backend running?
        </p>
      )}
    </div>
  );
}
