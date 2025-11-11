import App from '@/App.vue';
import ListChallenge from '@/components/challenges/ListChallenge.vue';
import Home from '@/views/Home.vue';
import Scoreboard from './views/Scoreboard.vue';
import { assertNever } from '@/utils';
import { createRouter, createWebHashHistory } from 'vue-router';

export enum ROUTENAME {
  LIST_CHALLENGE = 'list-challenges',
  SCOREBOARD = 'scoreboard',
}

export function getPath(name: ROUTENAME): string {
  switch (name) {
    case ROUTENAME.LIST_CHALLENGE:
      return '/challenge';
    case ROUTENAME.SCOREBOARD:
      return '/scoreboard';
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
  {
    path: getPath(ROUTENAME.SCOREBOARD),
    name: ROUTENAME.SCOREBOARD,
    component: Scoreboard,
  },
];

export const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

export default router;
