<script setup lang="ts">
import { Button } from './ui/button';
import { getSetup, logoutOnClient, removeSetupOnClient, useMe } from '@/core/auth';
import { useQuery } from '@tanstack/vue-query';
import { ref, computed, watch, reactive, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';

const open = ref(false);
const toggle = () => (open.value = !open.value);
const close = () => (open.value = false);
const label = computed(() => (open.value ? 'Close menu' : 'Open menu'));

const { isAuth, data: me } = useMe();

const isAdmin = computed(() => !!me.value?.administrator);

const guestLinks = [
  { name: 'Accueil', path: '/' },
  { name: 'Connexion', path: '/auth/login' },
  { name: 'Inscription', path: '/auth/register' },
];

const authLinks = reactive([
  { name: 'Challenges', path: '/challenges', sortOrder: 1 },
  { name: 'Classement', path: '/scoreboards', sortOrder: 1 },
  { name: 'Profil', path: '/profile', sortOrder: 1 },
  { name: 'Paramètres', path: '/settings/profile', sortOrder: 1 },
  { name: 'Déconnexion', path: '/auth/logout', sortOrder: 99 },
]);

const teamLink = reactive([{ name: 'Équipe', path: '/team', sortOrder: 1 }]);

const adminLink = reactive([{ name: 'Admin', path: '/admin/dashboard', sortOrder: 2 }]);

const links = computed(() => {
  if (!isAuth.value) return guestLinks;
  let results = [...authLinks];
  if (!isAdmin.value) {
    results = [...results, ...teamLink];
  } else {
    results = [...results, ...adminLink];
  }
  results.sort((a, b) => {
    return a.sortOrder - b.sortOrder;
  });
  return results;
});

const route = useRoute();
const isSetup = computed(() => route?.path == '/setup');
const isAdminPath = computed(() => route?.path.includes('/admin'));

const { data } = useQuery({
  queryKey: ['setup'],
  queryFn: getSetup,
  retry: false,
});

const router = useRouter();

const setup = computed(() => data.value?.is_setup);

watch(
  setup,
  async (newVal, _) => {
    console.log(newVal);
    if (typeof newVal !== 'undefined' && !newVal) {
      removeSetupOnClient();
      logoutOnClient();
      await router.push('/setup');
    }
  },
  { immediate: true },
);

const dark = ref(false);

onMounted(() => {
  if (typeof window === 'undefined') return;
  const storedTheme = localStorage.getItem('theme');
  if (storedTheme === 'dark') {
    dark.value = true;
    document.body.classList.add('dark');
  } else if (storedTheme === 'light') {
    dark.value = false;
    document.body.classList.remove('dark');
  }
});

watch(dark, (newVal) => {
  if (typeof window === 'undefined') return;
  localStorage.setItem('theme', newVal ? 'dark' : 'light');
});

function onThemeChange() {
  dark.value = !dark.value;
  if (dark.value) {
    document.body.classList.add('dark');
  } else {
    document.body.classList.remove('dark');
  }
}
</script>

<template>
  <div>
    <Button
      v-if="!open"
      variant="ghost"
      class="absolute top-5 right-32 z-30 cursor-pointer"
      @click="onThemeChange"
    >
      <span v-if="dark"> ☪ </span>
      <span v-else> 🔆 </span>
    </Button>
  </div>
  <nav
    class="font-barlow fixed top-0 right-0 z-20 flex w-max flex-row-reverse pt-3 pr-12 text-xl uppercase"
    v-if="!isSetup"
  >
    <button
      type="button"
      :aria-pressed="open"
      :aria-label="label"
      @click="toggle"
      class="bg-muted hover:bg-muted ml-4 inline-flex h-14 w-14 cursor-pointer flex-col justify-center rounded-full border p-2 transition-colors"
    >
      <svg
        viewBox="0 0 29 29"
        class="stroke-muted-foreground block h-10 w-10 origin-center transition-transform duration-400 ease-in-out transform-fill"
        stroke-linecap="round"
        fill="none"
        stroke="white"
        stroke-width="2"
        :class="open ? '-rotate-90' : 'rotate-0'"
      >
        <line x1="2.5" y1="11.5" x2="26.5" y2="11.5" />
        <line x1="2.5" y1="17.5" x2="26.5" y2="17.5" />
      </svg>
    </button>

    <ul
      class="navbar font-barlow bg-muted inline-flex items-center gap-4 rounded-[3.125rem] border px-6 py-3 text-xl opacity-0 transition-all duration-300 ease-in-out"
      :class="open ? 'visible opacity-100' : 'invisible opacity-0'"
    >
      <li v-for="link in links" :key="link.path" class="elementNavbar" role="none">
        <RouterLink :to="link.path" v-slot="{ href, isActive, navigate }">
          <a
            :href="href"
            @click="
              () => {
                navigate();
                close();
              }
            "
            class="link-underline"
            role="menuitem"
            :aria-current="isActive ? 'page' : undefined"
            :class="isActive ? 'font-medium' : ''"
          >
            {{ link.name }}
          </a>
        </RouterLink>
      </li>
    </ul>
  </nav>
</template>
