import Challenge from '@/pages/Challenge.vue';
import Home from '@/pages/Home.vue';
import { createRouter, createWebHistory } from 'vue-router';

const routes = [
  { path: '/', component: Home },
  { path: '/challenges', component: Challenge },
];

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});
