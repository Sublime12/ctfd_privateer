import axios from 'axios';
import { logoutOnClient } from './auth';

const api = axios.create({
  baseURL: 'https://privateer.localhost/api',
  headers: { 'Content-Type': 'application/json' },
  withCredentials: true,
});

// During local development, mark requests as admin so the backend returns
// hidden challenges (this is temporary until real auth is wired).
// Uses Vite's import.meta.env.DEV which is true in dev mode.
try {
  if (typeof import.meta !== 'undefined' && (import.meta as any).env?.DEV) {
    api.defaults.headers['X-Admin'] = 'true';
  }
} catch (e) {
  // ignore if import.meta is not available in some environments
}

api.interceptors.response.use(
  (response) => response,
  async (err) => {
    const status = err?.response?.status;

    if (status === 403) {
      const hasWindow = typeof window !== 'undefined';
      if (hasWindow) window.location.href = '/';
    }

    if (status === 401) {
      logoutOnClient();
    }

    return Promise.reject(err);
  },
);

export default api;
