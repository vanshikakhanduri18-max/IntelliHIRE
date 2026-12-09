import { type ReactNode, useCallback, useEffect, useMemo, useState } from "react";
import { asApiError, ErrorCode } from "../api/apiError";
import { authApi } from "../api/authApi";
import { tokenStorage } from "../api/tokenStorage";
import type { LoginForm, RegisterForm } from "../api/types";
import { AuthContext, type AuthContextValue, type AuthState } from "./authContext";

function initialAuthState(): AuthState {
  return tokenStorage.read() ? { status: "checking" } : { status: "signed-out" };
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>(initialAuthState);

  useEffect(() => tokenStorage.onClear(() => setState({ status: "signed-out" })), []);

  useEffect(() => {
    if (state.status !== "checking") return;
    let isCurrent = true;
    authApi.getMe().then(
      (user) => {
        if (isCurrent) setState({ status: "signed-in", user });
      },
      (caught: unknown) => {
        const error = asApiError(caught);
        if (isCurrent && !error.hasCode(ErrorCode.INVALID_TOKEN)) setState({ status: "unreachable", error });
      },
    );
    return () => {
      isCurrent = false;
    };
  }, [state.status]);

  const logIn = useCallback(async (form: LoginForm) => {
    const token = await authApi.login(form);
    tokenStorage.save(token.access_token);
    const user = await authApi.getMe();
    setState({ status: "signed-in", user });
  }, []);

  const signUp = useCallback(
    async (form: RegisterForm) => {
      await authApi.register(form);
      await logIn({ email: form.email, password: form.password });
    },
    [logIn],
  );

  const logOut = useCallback(() => tokenStorage.clear(), []);
  const retry = useCallback(() => setState({ status: "checking" }), []);

  const value = useMemo<AuthContextValue>(
    () => ({ state, logIn, signUp, logOut, retry }),
    [state, logIn, signUp, logOut, retry],
  );

  return <AuthContext value={value}>{children}</AuthContext>;
}
