import { Button } from "@/components/ui/button";

export interface FilterValues {
  q: string;
  platform: string;
  sort: string;
  min_score: string;
  hide_high: boolean;
}

const PLATFORMS = ["upwork", "fiverr", "linkedin", "freelancer", "peopleperhour", "other"];
const field = "h-9 rounded-md border border-slate-300 px-2 text-sm";

export function JobFilters({ values }: { values: FilterValues }) {
  return (
    <form method="get" className="flex flex-wrap items-end gap-3">
      <label className="flex flex-col gap-1 text-xs text-slate-600">
        Search
        <input name="q" defaultValue={values.q} placeholder="react, scraping..." className={field} />
      </label>
      <label className="flex flex-col gap-1 text-xs text-slate-600">
        Platform
        <select name="platform" defaultValue={values.platform} className={field}>
          <option value="">All</option>
          {PLATFORMS.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>
      </label>
      <label className="flex flex-col gap-1 text-xs text-slate-600">
        Min score
        <select name="min_score" defaultValue={values.min_score} className={field}>
          {["0", "4", "6", "8"].map((s) => (
            <option key={s} value={s}>
              {s === "0" ? "Any" : `${s}+`}
            </option>
          ))}
        </select>
      </label>
      <label className="flex flex-col gap-1 text-xs text-slate-600">
        Sort
        <select name="sort" defaultValue={values.sort} className={field}>
          <option value="newest">Newest</option>
          <option value="last_seen">Last seen</option>
        </select>
      </label>
      <label className="flex h-9 items-center gap-2 text-sm">
        <input type="checkbox" name="hide_high" value="1" defaultChecked={values.hide_high} />
        Hide high red flags
      </label>
      <Button type="submit">Apply</Button>
    </form>
  );
}
