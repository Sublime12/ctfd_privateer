<script setup lang="ts">
import GlobalDialog from '@/components/dialogs/GlobalDialog.vue';
import Navbar from '@/components/Navbar.vue';
import { VueQueryDevtools } from '@tanstack/vue-query-devtools';
import { Toaster } from '@/components/ui/sonner';
import Footer from './components/Footer.vue';
import 'vue-sonner/style.css';
import { useNotifications } from '@/composables/useNotifications';

useNotifications();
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
