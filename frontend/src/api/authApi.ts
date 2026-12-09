import { apiRequest } from "./client";
import type { LoginForm, RegisterForm, TokenData, UserData } from "./types";

const AUTH_PATH = "/api/auth";

export const authApi = {
  register: (form: RegisterForm) => apiRequest<UserData>(`${AUTH_PATH}/register`, { method: "POST", body: form }),
  login: (form: LoginForm) => apiRequest<TokenData>(`${AUTH_PATH}/login`, { method: "POST", body: form }),
  getMe: () => apiRequest<UserData>(`${AUTH_PATH}/me`),
};
