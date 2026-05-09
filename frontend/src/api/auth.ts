import { api } from "../lib/api";

export type AuthUser = {
  id: string;
  email: string;
  username: string;
  role: string;
};

export async function postSignIn(email: string, password: string): Promise<AuthUser> {
  const { data } = await api.post<AuthUser>("/auth/signin", {
    email,
    password,
  });
  return data;
}

export async function postSignUp(
  email: string,
  password: string,
  username: string,
): Promise<AuthUser> {
  const { data } = await api.post<AuthUser>("/auth/signup", {
    email,
    password,
    username,
  });
  return data;
}

export async function postLogout(): Promise<void> {
  await api.post("/auth/logout");
}

export async function postForgotPassword(email: string): Promise<void> {
  await api.post("/auth/forgot-password", { email });
}

export async function postResetPassword(token: string, newPassword: string): Promise<void> {
  await api.post("/auth/reset-password", {
    token,
    new_password: newPassword,
  });
}
