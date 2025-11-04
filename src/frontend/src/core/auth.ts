import api from "./api"

export type LoginPayload = { username: string; password: string }

export type ErrorBody = { detail?: string }

export async function login(payload: LoginPayload) {
  const res = await api.post<void>('/login', payload);
  return res.data
}
