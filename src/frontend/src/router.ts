import Challenge from './pages/Challenge.vue';
import Profile from './pages/Profile.vue';
import Home from './pages/Home.vue';
import { createRouter, createWebHistory } from 'vue-router';
import Login from './pages/auth/Login.vue';
import { isClientLoggedIn, isSetup } from './core/auth';
import Logout from './pages/auth/Logout.vue';
import Register from './pages/auth/Register.vue';
import Scoreboard from './pages/Scoreboard.vue';
import Setup from './pages/Setup.vue';
import SettingProfile from './pages/settings/Profile.vue';
import Password from './pages/settings/Password.vue';
import Team from './pages/settings/Team.vue';
import Layout from './pages/admin/Layout.vue';
import Dashboard from './pages/admin/Dashboard.vue';
import Orchestration from './pages/admin/Orchestration.vue';
import Upload from './pages/admin/Upload.vue';
import Theme from './pages/admin/Theme.vue';
import Discord from './pages/admin/Discord.vue';

const routes = [
  { path: '/', component: Home, meta: { auth: false, guest: false } },
  { path: '/setup', component: Setup, meta: { auth: false, guest: true, setup: true } },
  { path: '/challenges', component: Challenge, meta: { auth: true } },
  { path: '/scoreboards', component: Scoreboard, meta: { auth: true } },
  { path: '/auth/login', component: Login, meta: { guest: true } },
  { path: '/auth/register', component: Register, meta: { guest: true } },
  { path: '/auth/logout', component: Logout, meta: { auth: true } },
  { path: '/settings/profile', component: SettingProfile, meta: { auth: true } },
  { path: '/settings/password', component: Password, meta: { auth: true } },
  { path: '/settings/team', component: Team, meta: { auth: true } },
  { path: '/profile', component: Profile, meta: { auth: true } },
  {
    path: '/admin',
    component: Layout,
    meta: { auth: true },
    children: [
      {
        path: '',
        redirect: '/admin/dashboard',
      },
      {
        path: 'dashboard',
        component: Dashboard,
      },
      {
        path: 'orchestration',
        component: Orchestration,
      },
      {
        path: 'orchestration/upload',
        component: Upload,
      },
      {
        path: 'theme',
        component: Theme,
      },
      {
        path: 'discord',
        component: Discord,
      },
    ],
  },
  { path: '/auth/profile', component: Profile, meta: { auth: true } },
];

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

router.beforeEach(async (to) => {
  const authed = isClientLoggedIn();
  const setup = isSetup();
  if (!to.meta.setup && !setup) {
    return { path: '/setup' };
  }
  if (to.meta.setup && setup) {
    return { path: '/' };
  }
  if (to.meta.guest && authed) return { path: '/challenges' };
  if (to.meta.auth && !authed) return { path: '/auth/login', query: { redirect: to.fullPath } };
  return true;
});

export default router;
