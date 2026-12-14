"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { createProposal, saveProposalBody, type ProposalOptions } from "@/lib/api";
import type { Proposal } from "@/lib/types";

type Busy = "save" | "regenerate" | null;

export function ProposalEditor({ jobId, initial }: { jobId: number; initial: Proposal | null }) {
  const [proposal, setProposal] = useState<Proposal | null>(initial);
  const [text, setText] = useState(initial?.body ?? "");
  const [tone, setTone] = useState<NonNullable<ProposalOptions["tone"]>>("professional");
  const [length, setLength] = useState<NonNullable<ProposalOptions["length"]>>("medium");
  const [busy, setBusy] = useState<Busy>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const dirty = proposal !== null && text !== proposal.body;

  async function run(kind: Exclude<Busy, null>, action: () => Promise<Proposal>, done: string) {
    setBusy(kind);
    setError(null);
    setMessage(null);
    try {
      const next = await action();
      setProposal(next);
      setText(next.body);
      setMessage(done);
    } catch {
      setError(kind === "save" ? "Could not save the edit." : "Could not write a new draft.");
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="space-y-3">
      {proposal ? (
        <textarea
          aria-label="Proposal text"
          className="h-64 w-full rounded-md border border-slate-300 p-3 text-sm"
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
      ) : (
        <p className="text-sm text-slate-500">No draft yet. Generate one from your portfolio.</p>
      )}
      <div className="flex flex-wrap items-center gap-2">
        <select
          aria-label="Tone"
          className="h-9 rounded-md border border-slate-300 px-2 text-sm"
          value={tone}
          onChange={(e) => setTone(e.target.value as typeof tone)}
        >
          <option value="professional">Professional</option>
          <option value="friendly">Friendly</option>
          <option value="concise">Concise</option>
        </select>
        <select
          aria-label="Length"
          className="h-9 rounded-md border border-slate-300 px-2 text-sm"
          value={length}
          onChange={(e) => setLength(e.target.value as typeof length)}
        >
          <option value="short">Short</option>
          <option value="medium">Medium</option>
          <option value="long">Long</option>
        </select>
        <Button
          variant="outline"
          disabled={busy !== null}
          onClick={() =>
            run("regenerate", () => createProposal(jobId, { tone, length }), "New draft written.")
          }
        >
          {busy === "regenerate" ? "Writing..." : proposal ? "Regenerate" : "Generate"}
        </Button>
        {proposal && (
          <Button
            disabled={!dirty || busy !== null || text.trim() === ""}
            onClick={() => run("save", () => saveProposalBody(jobId, proposal.id, text), "Saved.")}
          >
            {busy === "save" ? "Saving..." : "Save edit"}
          </Button>
        )}
      </div>
      {message && <p className="text-sm text-emerald-700">{message}</p>}
      {error && <p className="text-sm text-red-700">{error}</p>}
    </div>
  );
}
