import { Badge } from "@/components/ui/badge";
import type { RedFlagReport } from "@/lib/types";

const TONE = { low: "meh", medium: "meh", high: "poor" } as const;

export function RedFlagBadge({ report }: { report: RedFlagReport | null }) {
  if (!report || report.flags.length === 0 || !report.max_severity) return null;
  const n = report.flags.length;
  return (
    <Badge tone={TONE[report.max_severity]}>
      {n} red flag{n === 1 ? "" : "s"} ({report.max_severity})
    </Badge>
  );
}
