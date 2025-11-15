import cookie from 'js-cookie';
import api from './api';
import { computed } from 'vue';
import { useQuery, useQueryClient } from '@tanstack/vue-query';

export type LoginPayload = { username: string; password: string };
export type RegisterPayload = { username: string; password: string };

export type ErrorBody = { detail?: string };

const loggedInToken = 'integ';

export function logoutOnClient() {
  if (typeof window === 'undefined') return;
  window.localStorage.removeItem(loggedInToken);
  cookie.remove('auth');
}

export function isClientLoggedIn() {
  if (typeof window === 'undefined') return;
  const item = window.localStorage.getItem(loggedInToken);
  if (!item) return false;
  const now = new Date();
  if (now.getTime() > Number(item)) {
    window.localStorage.removeItem(loggedInToken);
    return false;
  }
  return true;
}

const setupToken = 'setup';

export function isSetup() {
  if (typeof window === 'undefined') return;
  const item = window.localStorage.getItem(setupToken);
  if (!item) return false;
  const now = new Date();
  if (now.getTime() > Number(item)) {
    window.localStorage.removeItem(loggedInToken);
    return false;
  }
  return true;
}

export function setupOnClient() {
  if (typeof window === 'undefined') return;
  const ttl = 7200000;
  const now = new Date();
  const value = (now.getTime() + ttl).toString();

  window.localStorage.setItem(setupToken, value);
}

export function loginOnClient() {
  if (typeof window === 'undefined') return;
  const ttl = 7200000;
  const now = new Date();
  const value = (now.getTime() + ttl).toString();

  window.localStorage.setItem(loggedInToken, value);
}

interface Setup {
  settings: {
    name: string;
    slogan: string;
    description: string;
  };
  is_setup: boolean;
}

export async function getSetup(payload: any) {
  const res = await api.get<Setup>('/setup', payload);
  return res.data;
}

export interface SetupPayload {
  name: string;
  slogan: string;
  description: string;
  mode: string;
  username: string;
  password: string;
}

export async function setup(payload: SetupPayload) {
  const res = await api.post<void>('/setup', payload);
  return res.data;
}

export async function login(payload: LoginPayload) {
  const res = await api.post<void>('/auth/login', payload);
  return res.data;
}

export async function register(payload: RegisterPayload) {
  const res = await api.post<void>('/auth/register', payload);
  return res.data;
}

export async function logout(payload: LoginPayload) {
  const res = await api.post<void>('/auth/logout', payload);
  return res.data;
}

export interface User {
  id: number;
  username: string;
  administrator?: boolean;
  affiliation: string;
  team: string;
  team_captain: boolean;
}

export async function me() {
  try {
    const res = await api.get<User>('/auth/me');
    return res.data;
  } catch (e: any) {
    // guest
    if (e?.response?.status === 401) return null;
    throw e;
  }
}

export function useMe() {
  const query = useQuery({
    queryKey: ['me'],
    queryFn: me,
    retry: false,
    // Always refetch the current user when components mount so the UI
    // reflects the current server-side session state (prevents stale
    // cached admin flags from showing admin-only UI to regular users).
    refetchOnMount: true,
    refetchOnWindowFocus: true,
    staleTime: 0,
  });
  const user = query.data;

  return {
    isAuth: computed(() => !!user.value?.username),
    isAdmin: computed(() => !!user.value?.administrator),
    team: computed(() => user.value?.team ?? null),
    teamCaptain: computed(() => !!user.value?.team_captain ?? false),
  };
}

export function useManager() {
  const queryClient = useQueryClient();

  function updateMe(patch: Partial<User>) {
    queryClient.setQueryData(['me'], (old: User | undefined) => {
      if (!old) return patch as User;
      return { ...old, ...patch };
    });
  }

  function refetchMe() {
    return queryClient.invalidateQueries({ queryKey: ['me'] });
  }

  return { updateMe, refetchMe };
}

export interface ProfilePayload {
  username: string;
  affiliation?: string;
}

export async function profile(payload: ProfilePayload) {
  const res = await api.post<void>('/settings/profile', payload);
  return res.data;
}

export interface ChangePasswordPayload {
  current_password: string;
  new_password: string;
}

export async function password(payload: ChangePasswordPayload) {
  const res = await api.post<void>('/settings/password', payload);
  return res.data;
}

export interface Challenge {
  id: number;
  challenge: string;
  points: number;
  time: string;
}

export interface Summary {
  data: any;
  solves: Challenge[];
  points: number;
  rank: number;
}

export async function summary(payload: any) {
  const res = await api.get<Summary>('/profile', payload);
  return res.data;
}
