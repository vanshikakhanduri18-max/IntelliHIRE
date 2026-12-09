import { interviewApi } from "../../api/interviewApi";
import { Alert } from "../../components/feedback/Alert";
import { Button } from "../../components/ui/Button";
import { DescriptionList } from "../../components/ui/DescriptionList";
import { useApiAction } from "../../hooks/useApiAction";
import { describeSessionSetup } from "../sessions/sessionDescriptions";
import type { SessionViewProps } from "./sessionViewProps";
import { reloadWhenSessionIsStale } from "./staleSession";

export function ReadyView({ session, onSessionChange, onSessionStale }: SessionViewProps) {
  const action = useApiAction({ recover: reloadWhenSessionIsStale(onSessionStale) });

  async function handleStart() {
    const started = await action.run(() => interviewApi.startSession(session.id));
    if (started) {
      onSessionChange(started);
    }
  }

  return (
    <section className="stack">
      <h1>Ready to start</h1>
      <DescriptionList
        items={[...describeSessionSetup(session), { term: "Questions", details: session.total_questions }]}
      />
      <Alert message={action.error?.message} />
      <div className="toolbar">
        <Button onClick={handleStart} disabled={action.isRunning}>
          Start
        </Button>
      </div>
    </section>
  );
}
