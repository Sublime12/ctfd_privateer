<script setup lang="ts">
import GlobalDialog from '@/components/dialogs/GlobalDialog.vue';
import Navbar from '@/components/Navbar.vue';
import { VueQueryDevtools } from '@tanstack/vue-query-devtools';
import { Toaster } from '@/components/ui/sonner';
import 'vue-sonner/style.css';
</script>

<template>
  <Navbar />
  <GlobalDialog />
  <RouterView />
  <Toaster />
  <VueQueryDevtools />
</template>
