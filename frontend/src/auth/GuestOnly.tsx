import { type Location, Navigate, Outlet, useLocation } from "react-router";
import { paths } from "../app/paths";
import { AuthGate } from "./AuthGate";
import { useAuth } from "./useAuth";

interface RedirectState {
  from?: Location;
}

export function GuestOnly() {
  const { state } = useAuth();
  const location = useLocation();

  if (state.status === "signed-in") {
    const from = (location.state as RedirectState | null)?.from;
    return <Navigate to={from ? `${from.pathname}${from.search}` : paths.dashboard} replace />;
  }
  return (
    <AuthGate>
      <Outlet />
    </AuthGate>
  );
}
