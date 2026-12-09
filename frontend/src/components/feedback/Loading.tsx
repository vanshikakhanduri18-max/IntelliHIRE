export function Loading({ label = "Loading…" }: { label?: string }) {
  return <output className="loading">{label}</output>;
}
