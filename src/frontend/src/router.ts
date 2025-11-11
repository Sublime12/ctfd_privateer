import App from '@/App.vue';
import ListChallenge from '@/components/challenges/ListChallenge.vue';
import Home from '@/views/Home.vue';
import { assertNever } from '@/utils';
import { createRouter, createWebHashHistory } from 'vue-router';

export enum ROUTENAME {
  LIST_CHALLENGE = 'list-challenges',
}

export function getPath(name: ROUTENAME): string {
  switch (name) {
    case ROUTENAME.LIST_CHALLENGE:
      return '/challenge';
    default:
      assertNever(name);
  }
}

const routes = [
  { path: '/', name: 'Home', component: Home },
  {
    path: getPath(ROUTENAME.LIST_CHALLENGE),
    name: ROUTENAME.LIST_CHALLENGE,
    component: ListChallenge,
  },
];

export const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

export default router;
