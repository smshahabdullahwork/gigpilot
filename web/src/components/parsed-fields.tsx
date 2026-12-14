import { Badge } from "@/components/ui/badge";
import { formatBudget, formatClient } from "@/lib/format";
import type { ParsedJob } from "@/lib/types";

function Row({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="flex gap-4 py-1.5 text-sm">
      <dt className="w-28 shrink-0 text-slate-500">{label}</dt>
      <dd>{children}</dd>
    </div>
  );
}

export function ParsedFields({ parsed }: { parsed: ParsedJob | null | undefined }) {
  if (!parsed) {
    return <p className="text-sm text-slate-500">This job has not been parsed yet.</p>;
  }
  const client = formatClient(parsed.client);
  return (
    <dl className="divide-y divide-slate-100">
      <Row label="Budget">{formatBudget(parsed.budget)}</Row>
      <Row label="Level">{parsed.level ?? "Not stated"}</Row>
      <Row label="Duration">{parsed.duration ?? "Not stated"}</Row>
      <Row label="Proposals">{parsed.proposals ?? "Not stated"}</Row>
      <Row label="Client">{client.length ? client.join(" · ") : "Not stated"}</Row>
      <Row label="Skills">
        {parsed.skills.length ? (
          <span className="flex flex-wrap gap-1.5">
            {parsed.skills.map((skill) => (
              <Badge key={skill}>{skill}</Badge>
            ))}
          </span>
        ) : (
          "Not stated"
        )}
      </Row>
    </dl>
  );
}
