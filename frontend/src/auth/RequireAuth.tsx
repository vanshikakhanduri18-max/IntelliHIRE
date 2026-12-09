import { Navigate, Outlet, useLocation } from "react-router";
import { paths } from "../app/paths";
import { AuthGate } from "./AuthGate";
import { useAuth } from "./useAuth";

export function RequireAuth() {
  const { state } = useAuth();
  const location = useLocation();

  if (state.status === "signed-out") {
    return <Navigate to={paths.login} replace state={{ from: location }} />;
  }
  return (
    <AuthGate>
      <Outlet />
    </AuthGate>
  );
}
