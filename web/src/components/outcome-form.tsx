"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { saveOutcome, type OutcomeInput } from "@/lib/api";
import type { Proposal } from "@/lib/types";

const CURRENCIES = ["USD", "PKR", "GBP", "EUR"];
const field = "h-8 rounded-md border border-slate-300 px-2 text-sm";

/** Connects for any sent proposal, plus what it paid once hired. Feeds the analytics page. */
export function OutcomeForm({ proposal }: { proposal: Proposal }) {
  const [message, setMessage] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function save(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const outcome: OutcomeInput = {};
    // Blank means "no change", so it must not be sent as 0.
    const connects = String(data.get("connects") ?? "");
    const earned = String(data.get("earned") ?? "");
    if (connects) outcome.connects_spent = Number(connects);
    if (earned) {
      outcome.earned_amount = Number(earned);
      outcome.earned_currency = String(data.get("currency"));
    }
    setBusy(true);
    setMessage(null);
    try {
      await saveOutcome(proposal.job_id, proposal.id, outcome);
      setMessage("Saved");
    } catch {
      setMessage("Could not save. Check the values and try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={save} className="flex flex-wrap items-end gap-2 text-xs text-slate-600">
      <label className="flex flex-col gap-1">
        Connects spent
        <input
          name="connects"
          type="number"
          min={0}
          max={1000}
          defaultValue={proposal.connects_spent ?? ""}
          className={`${field} w-28`}
        />
      </label>
      {proposal.status === "hired" && (
        <>
          <label className="flex flex-col gap-1">
            Earned
            <input
              name="earned"
              type="number"
              min={0}
              step="any"
              defaultValue={proposal.earned_amount ?? ""}
              className={`${field} w-28`}
            />
          </label>
          <label className="flex flex-col gap-1">
            Currency
            <select
              name="currency"
              defaultValue={proposal.earned_currency ?? "USD"}
              className={field}
            >
              {CURRENCIES.map((code) => (
                <option key={code}>{code}</option>
              ))}
            </select>
          </label>
        </>
      )}
      <Button type="submit" size="sm" variant="outline" disabled={busy}>
        Save
      </Button>
      {message && (
        <span role="status" className="pb-2">
          {message}
        </span>
      )}
    </form>
  );
}
