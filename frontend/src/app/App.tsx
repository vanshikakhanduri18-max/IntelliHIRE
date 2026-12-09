import { AuthProvider } from "../auth/AuthProvider";
import { AppRouter } from "./AppRouter";

export function App() {
  return (
    <AuthProvider>
      <AppRouter />
    </AuthProvider>
  );
}
