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
