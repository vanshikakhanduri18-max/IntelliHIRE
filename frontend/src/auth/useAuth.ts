import { use } from "react";
import type { UserData } from "../api/types";
import { AuthContext, type AuthContextValue } from "./authContext";

export function useAuth(): AuthContextValue {
  const value = use(AuthContext);
  if (!value) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return value;
}

export function useCurrentUser(): UserData {
  const { state } = useAuth();
  if (state.status !== "signed-in") {
    throw new Error("useCurrentUser must be used on a page behind RequireAuth");
  }
  return state.user;
}
