const WORDS_KEPT_UPPER_CASE = new Set(["HR"]);

export function formatEnumLabel(value: string): string {
  return value
    .split("_")
    .map((word) => (WORDS_KEPT_UPPER_CASE.has(word) ? word : word.charAt(0) + word.slice(1).toLowerCase()))
    .join(" ");
}

export function formatDateTime(value: string | null): string {
  return value === null ? "—" : new Date(value).toLocaleString();
}

export function formatCountdown(totalSeconds: number): string {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

export function formatMinutes(minutes: number): string {
  return `${minutes} minutes`;
}
