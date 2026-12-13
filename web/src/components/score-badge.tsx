import { Badge } from "@/components/ui/badge";
import { scoreTone } from "@/lib/score";

export function ScoreBadge({ score }: { score: number | null }) {
  return (
    <Badge tone={scoreTone(score)} title="Overall fit score out of 10">
      {score === null ? "not scored" : `${score.toFixed(1)} / 10`}
    </Badge>
  );
}
