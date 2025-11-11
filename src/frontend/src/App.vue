<script setup lang="ts">
import GlobalDialog from '@/components/dialogs/GlobalDialog.vue';
import Navbar from '@/components/Navbar.vue';
import { VueQueryDevtools } from '@tanstack/vue-query-devtools';
</script>

<template>
  <div class="bg-zinc-950 text-zinc-50">
    <Navbar />
    <GlobalDialog />
    <RouterView />
    <VueQueryDevtools />
  </div>
</template>
