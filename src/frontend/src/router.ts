import Challenge from '@/pages/Challenge.vue';
import Home from '@/pages/Home.vue';
import Login from '@/pages/Login.vue';
import { createRouter, createWebHistory } from 'vue-router';
import { me, queryClient } from '@/core/auth';

const routes = [
  { path: '/', component: Home, meta: {} },
  { path: '/challenges', component: Challenge, meta: { auth: true } },
  { path: '/auth/login', component: Login, meta: { guest: true } },
];

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

export async function isAuthenticated(): Promise<boolean> {
  const cached = queryClient.getQueryData(['me']);
  if (cached !== undefined) return !!cached;

  const data = await queryClient.fetchQuery({
    queryKey: ['me'],
    queryFn: me,
    retry: false,
  });
  return !!data;
}

router.beforeEach(async (to) => {
  const authed = await isAuthenticated();
  if (to.meta.guest && authed) return { path: '/challenges' };
  if (to.meta.auth && !authed) return { path: '/auth/login', query: { redirect: to.fullPath } };
  return true;
});
