import type { ReactNode } from "react";
import { Alert } from "../components/feedback/Alert";
import { Loading } from "../components/feedback/Loading";
import { Button } from "../components/ui/Button";
import { useAuth } from "./useAuth";

export function AuthGate({ children }: { children: ReactNode }) {
  const { state, retry } = useAuth();

  if (state.status === "checking") {
    return <Loading label="Checking your login…" />;
  }
  if (state.status === "unreachable") {
    return (
      <div className="page stack">
        <Alert message={state.error.message} />
        <Button onClick={retry}>Try again</Button>
      </div>
    );
  }
  return children;
}
