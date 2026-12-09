import { Outlet } from "react-router";

export function AuthLayout() {
  return (
    <main className="auth-layout">
      <div className="auth-layout__card">
        <p className="auth-layout__brand">IntelliHire</p>
        <Outlet />
      </div>
    </main>
  );
}
