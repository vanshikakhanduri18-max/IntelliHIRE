import { Link, NavLink, Outlet, useNavigate } from "react-router";
import { paths } from "../../app/paths";
import { useAuth } from "../../auth/useAuth";
import { Button } from "../ui/Button";

export function AppLayout() {
  const { logOut } = useAuth();
  const navigate = useNavigate();

  function handleLogOut() {
    logOut();
    navigate(paths.login, { replace: true });
  }

  return (
    <div className="app">
      <header className="app-header">
        <Link to={paths.dashboard} className="app-header__brand">
          IntelliHire
        </Link>
        <nav className="app-header__nav" aria-label="Main">
          <NavLink to={paths.dashboard}>Dashboard</NavLink>
          <NavLink to={paths.newInterview}>New interview</NavLink>
          <NavLink to={paths.history} end>
            History
          </NavLink>
          <NavLink to={paths.profile}>Profile</NavLink>
          <Button variant="link" onClick={handleLogOut}>
            Log out
          </Button>
        </nav>
      </header>
      <main className="page">
        <Outlet />
      </main>
    </div>
  );
}
