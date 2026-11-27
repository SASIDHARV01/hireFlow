export function formatScore(value: number | null | undefined) {
  return value == null ? "Not available" : `${Number(value.toFixed(1))}%`;
}

export function formatDate(value: string) {
  // PostgreSQL timestamps without a zone are treated as UTC, consistently across clients.
  const normalized = /(?:Z|[+-]\d{2}:\d{2})$/i.test(value) ? value : `${value}Z`;
  const date = new Date(normalized);
  if (!Number.isFinite(date.getTime())) return "Date unavailable";
  return new Intl.DateTimeFormat("en", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }).format(date);
}

const profileLabels: Record<string, string> = {
  interested_field: "Field of interest", experience_level: "Experience level",
  career_goal: "Career goal", daily_learning_minutes: "Daily learning time",
};
export function profileLabel(field: string) {
  return profileLabels[field] ?? field.replaceAll("_", " ");
}
