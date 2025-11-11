<script setup lang="ts">
import GlobalDialog from '@/components/dialogs/GlobalDialog.vue';
import Navbar from '@/components/Navbar.vue';
import { VueQueryDevtools } from '@tanstack/vue-query-devtools';
</script>

<template>
  <Navbar />
  <GlobalDialog />
  <RouterView />
  <VueQueryDevtools />
  <Toaster />
</template>
