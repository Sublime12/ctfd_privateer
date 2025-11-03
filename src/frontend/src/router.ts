import App from "@/App.vue";
import ListChallenge from "@/components/challenges/components/ListChallenge.vue";
import { assertNever } from "@/utils";
import { createRouter, createWebHashHistory } from "vue-router";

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
  { path: getPath(ROUTENAME.LIST_CHALLENGE), component: ListChallenge },
]

export const router = createRouter({
  history: createWebHashHistory(),
  routes,
});