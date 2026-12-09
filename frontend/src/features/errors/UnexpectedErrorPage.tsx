import { GENERIC_ERROR_MESSAGE } from "../../api/apiError";
import { Alert } from "../../components/feedback/Alert";
import { Button } from "../../components/ui/Button";

export function UnexpectedErrorPage() {
  return (
    <main className="page stack">
      <Alert message={GENERIC_ERROR_MESSAGE} />
      <div className="toolbar">
        <Button onClick={() => window.location.reload()}>Reload the page</Button>
      </div>
    </main>
  );
}
