export const PERIODS = [
  { value: "30", label: "30 days" },
  { value: "90", label: "90 days" },
  { value: "365", label: "Year" },
  { value: "", label: "All time" },
] as const;

/** Days from the URL, or undefined (all time) for anything that is not an offered period. */
export function parsePeriod(raw: string | undefined): number | undefined {
  return raw && PERIODS.some((p) => p.value === raw) ? Number(raw) : undefined;
}
