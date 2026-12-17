import type { Budget, ClientStats } from "./types";

const SYMBOLS: Record<string, string> = { USD: "$", GBP: "£", EUR: "€" };

function money(value: number, currency: string): string {
  const symbol = SYMBOLS[currency] ?? `${currency} `;
  return `${symbol}${value.toLocaleString("en-US")}`;
}

export function formatBudget(budget: Budget | null | undefined): string {
  if (!budget || (budget.min === null && budget.max === null)) return "Not stated";
  const suffix = budget.type === "hourly" ? "/hr" : "";
  const { min, max, currency } = budget;
  if (min !== null && max !== null && min !== max) {
    return `${money(min, currency)} – ${money(max, currency)}${suffix}`;
  }
  return `${money((min ?? max) as number, currency)}${suffix}`;
}

export function formatClient(client: ClientStats): string[] {
  const parts: string[] = [];
  if (client.payment_verified !== null) {
    parts.push(client.payment_verified ? "Payment verified" : "Payment not verified");
  }
  if (client.rating !== null) parts.push(`${client.rating.toFixed(1)} rating`);
  if (client.total_spent !== null) parts.push(`${money(client.total_spent, "USD")} spent`);
  if (client.hires !== null) parts.push(`${client.hires} hires`);
  if (client.country) parts.push(client.country);
  return parts;
}

/** Rates are null when nothing was sent, which is not the same as 0%. */
export function formatRate(rate: number | null): string {
  return rate === null ? "–" : `${Math.round(rate * 100)}%`;
}

export function formatPkr(value: number | null): string {
  return value === null ? "–" : `Rs ${Math.round(value).toLocaleString("en-US")}`;
}

/** Short form for chart labels: Rs 45K, Rs 1.2M. */
export function formatPkrShort(value: number): string {
  const short = new Intl.NumberFormat("en-US", { notation: "compact", maximumFractionDigits: 1 });
  return `Rs ${short.format(value)}`;
}

/** LLM spend is tiny per call, so keep four decimals below a cent: $0.0042. */
export function formatUsd(value: number): string {
  return `$${value.toFixed(value > 0 && value < 0.01 ? 4 : 2)}`;
}

/** "2026-12" -> "Dec 2026". */
export function formatMonth(month: string): string {
  const [year, number] = month.split("-").map(Number);
  return new Date(Date.UTC(year, number - 1, 1)).toLocaleDateString("en-US", {
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}
