import { createContext } from "react";
import type { ApiError } from "../api/apiError";
import type { LoginForm, RegisterForm, UserData } from "../api/types";

export type AuthState =
  | { status: "checking" }
  | { status: "signed-out" }
  | { status: "signed-in"; user: UserData }
  | { status: "unreachable"; error: ApiError };

export interface AuthContextValue {
  state: AuthState;
  logIn: (form: LoginForm) => Promise<void>;
  signUp: (form: RegisterForm) => Promise<void>;
  logOut: () => void;
  retry: () => void;
}

export const AuthContext = createContext<AuthContextValue | null>(null);
