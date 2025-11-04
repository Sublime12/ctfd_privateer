import { QueryClient } from '@tanstack/query-core';
import api from './api';
import { computed } from 'vue';
import { useQuery, useQueryClient } from '@tanstack/vue-query';

export type LoginPayload = { username: string; password: string };

export type ErrorBody = { detail?: string };

export const queryClient = new QueryClient({});

export async function login(payload: LoginPayload) {
  const res = await api.post<void>('/login', payload);
  return res.data;
}

export interface User {
  id: number;
  username: string;
}

export async function me() {
  try {
    const res = await api.get<User>('/me');
    return res.data;
  } catch (e: any) {
    // guest
    if (e?.response?.status === 401) return null;
    throw e;
  }
}

export function useMe() {
  const queryClient = useQueryClient();

  const query = useQuery({
    queryKey: ['me'],
    queryFn: me,
    retry: false,
    staleTime: 60_000,
    refetchOnWindowFocus: false,
  });

  const isAuth = computed(() => !!query.data.value);

  const refresh = () => queryClient.invalidateQueries({ queryKey: ['me'] });

  return {
    ...query,
    isAuth,
    refresh,
  };
}
