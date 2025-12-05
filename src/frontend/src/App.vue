<script setup lang="ts">
import { ref, onMounted } from 'vue';
import GlobalDialog from '@/components/dialogs/GlobalDialog.vue';
import Navbar from '@/components/Navbar.vue';
import { VueQueryDevtools } from '@tanstack/vue-query-devtools';
import { Toaster } from '@/components/ui/sonner';
import Footer from './components/Footer.vue';
import 'vue-sonner/style.css';
import { useNotifications } from '@/composables/useNotifications';

useNotifications();

const primaryColor = ref('#f97316');
const challengeColor = ref('#22c55e');

function applyPrimary(value: string) {
  primaryColor.value = value;
  if (typeof document !== 'undefined') {
    document.body.style.setProperty('--primary', value);
  }
  if (typeof window !== 'undefined') {
    window.localStorage.setItem('primaryColor', value);
  }
}

function applyChallenge(value: string) {
  challengeColor.value = value;
  if (typeof document !== 'undefined') {
    document.body.style.setProperty('--color-challenge', value);
  }
  if (typeof window !== 'undefined') {
    window.localStorage.setItem('challengeColor', value);
  }
}

function initTheme() {
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  const rootStyle = getComputedStyle(document.body);

  const storedPrimary = window.localStorage.getItem('primaryColor');
  const storedChallenge = window.localStorage.getItem('challengeColor');

  const initialPrimary =
    storedPrimary || rootStyle.getPropertyValue('--primary').trim() || primaryColor.value;

  const initialChallenge =
    storedChallenge ||
    rootStyle.getPropertyValue('--color-challenge').trim() ||
    challengeColor.value;

  applyPrimary(initialPrimary);
  applyChallenge(initialChallenge);
}

onMounted(() => {
  initTheme();
});

</script>

<template>
  <div id="app" class="flex min-h-screen flex-col">
    <Navbar />
    <GlobalDialog />
    <Toaster />
    <VueQueryDevtools />
    <main class="grow">
      <RouterView />
    </main>
    <Footer />
  </div>
</template>
