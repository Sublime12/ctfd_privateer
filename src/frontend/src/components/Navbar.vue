<script setup lang="ts">
import { RouterLink } from 'vue-router';
import { useMe } from '@/core/auth';
import { ref, computed } from 'vue';
const open = ref(false);
const label = computed(() => (open.value ? 'open menu' : 'close menu'));
const toggle = () => {
  open.value = !open.value;
};

const { isAuth } = useMe();
const authLinks = [
  { name: 'Home', path: '/' },
  { name: 'Challenges', path: '/challenges' },
  { name: 'Scoreboards', path: '/scoreboards' },
];
const guestLinks = [
  { name: 'Home', path: '/' },
  { name: 'Login', path: '/auth/login' },
];
const links = computed(() => (isAuth.value ? authLinks : guestLinks));
</script>

<template>
  {{ isAuth }}
  <nav class="font-barlow absolute right-0 flex flex-row-reverse pt-6 pr-12 text-xl uppercase">
    <button
      type="button"
      :aria-pressed="open"
      :aria-label="label"
      @click="toggle"
      class="ml-4 inline-flex h-14 w-14 cursor-pointer flex-col justify-center rounded-full bg-gray-400 p-2 transition-colors hover:bg-gray-800"
    >
      <svg
        viewBox="0 0 29 29"
        class="block h-10 w-10 origin-center stroke-white transition-transform duration-400 ease-in-out transform-fill"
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
      class="navbar font-barlow inline-flex items-center gap-4 rounded-[3.125rem] bg-gray-400 px-6 py-3 text-xl text-white opacity-0 transition-all duration-300 ease-in-out"
      :class="open ? 'visible opacity-100' : 'invisible opacity-0'"
    >
      <li v-for="(link, i) in links" :key="link.path" class="elementNavbar flex items-center">
        <RouterLink :to="link.path" class="link-underline">{{ link.name }}</RouterLink>
        <span
          v-if="i !== links.length - 1"
          class="mx-1 h-6 bg-white xl:w-0.5"
          aria-hidden="true"
        ></span>
      </li>
    </ul>
  </nav>
</template>
