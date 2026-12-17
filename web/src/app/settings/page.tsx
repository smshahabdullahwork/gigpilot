import { CostWidget } from "@/components/cost-widget";
import { NotificationsToggle } from "@/components/notifications-toggle";
import { fetchDailyCosts, fetchNotificationSettings } from "@/lib/api";
import type { CostReport, NotificationSettings } from "@/lib/types";

export default async function Settings() {
  let settings: NotificationSettings | null = null;
  let costs: CostReport | null = null;
  try {
    [settings, costs] = await Promise.all([fetchNotificationSettings(), fetchDailyCosts()]);
  } catch {
    // Rendered as the error message below.
  }

  return (
    <div className="max-w-2xl space-y-6">
      <h1 className="text-xl font-semibold">Settings</h1>
      {settings && costs ? (
        <>
          <NotificationsToggle initial={settings} />
          <section className="space-y-3">
            <h2 className="font-semibold">LLM cost</h2>
            <CostWidget report={costs} />
          </section>
        </>
      ) : (
        <p className="rounded-md bg-red-50 p-3 text-sm text-red-800">
          Could not reach the GigPilot API. Is the backend running?
        </p>
      )}
    </div>
  );
}
