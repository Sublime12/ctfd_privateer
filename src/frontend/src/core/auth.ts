import { QueryClient } from "@tanstack/query-core";
import api from "./api"

export type LoginPayload = { username: string; password: string }

export type ErrorBody = { detail?: string }

export const queryClient = new QueryClient({});

export async function login(payload: LoginPayload) {
  const res = await api.post<void>('/login', payload);
  return res.data
}

export interface User {
  id: number
  username: string
}

export async function me() {
  const res = await api.get<User>('/me');
  return res.data
}
