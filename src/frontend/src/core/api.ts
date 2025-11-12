import axios from 'axios';
import { logoutOnClient } from './auth';

const api = axios.create({
  baseURL: 'https://privateer.localhost/api',
  headers: { 'Content-Type': 'application/json' },
  withCredentials: true,
});

try {
  if (typeof import.meta !== 'undefined' && (import.meta as any).env?.DEV) {
    api.defaults.headers['X-Admin'] = 'true';
  }
} catch (e) {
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
