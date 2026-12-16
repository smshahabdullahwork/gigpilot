"use client";

import Link from "next/link";
import { useState } from "react";
import { CopyButton } from "@/components/copy-button";
import { OutcomeForm } from "@/components/outcome-form";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { setProposalStatus } from "@/lib/api";
import { actionLabel, statusLabel } from "@/lib/status";
import type { Proposal, ProposalStatus } from "@/lib/types";

export function QueueCard({ initial, jobTitle }: { initial: Proposal; jobTitle?: string | null }) {
  const [proposal, setProposal] = useState(initial);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function move(target: ProposalStatus) {
    setBusy(true);
    setError(null);
    try {
      setProposal(await setProposalStatus(proposal.job_id, proposal.id, target));
    } catch {
      setError("That change is not allowed right now.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <li className="space-y-3 rounded-lg border border-slate-200 p-4">
      <div className="flex items-start justify-between gap-3">
        <Link href={`/jobs/${proposal.job_id}`} className="font-medium hover:underline">
          {jobTitle ?? `Job #${proposal.job_id}`}
        </Link>
        <Badge>{statusLabel(proposal.status)}</Badge>
      </div>
      <p className="whitespace-pre-wrap text-sm text-slate-700">{proposal.body}</p>
      <div className="flex flex-wrap items-center gap-2">
        <CopyButton text={proposal.body} label="Copy proposal" />
        {proposal.next_statuses.map((target) => (
          <Button
            key={target}
            size="sm"
            variant={target === "lost" ? "ghost" : "default"}
            disabled={busy}
            onClick={() => move(target)}
          >
            {actionLabel(target)}
          </Button>
        ))}
      </div>
      {proposal.sent_at && (
        <OutcomeForm key={`${proposal.id}-${proposal.status}`} proposal={proposal} />
      )}
      {error && <p className="text-sm text-red-700">{error}</p>}
    </li>
  );
}
