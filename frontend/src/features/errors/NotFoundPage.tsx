import { paths } from "../../app/paths";
import { ButtonLink } from "../../components/ui/Button";

export function NotFoundPage({ title = "Page not found" }: { title?: string }) {
  return (
    <section className="stack">
      <h1>{title}</h1>
      <p>It does not exist, or it belongs to another account.</p>
      <div className="toolbar">
        <ButtonLink to={paths.dashboard}>Go to the dashboard</ButtonLink>
      </div>
    </section>
  );
}
