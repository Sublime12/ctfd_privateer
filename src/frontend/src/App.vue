<script setup lang="ts">
import GlobalDialog from '@/components/dialogs/GlobalDialog.vue';
import Navbar from '@/components/Navbar.vue';
import Footer from './components/Footer.vue';
</script>

<template>
  <div id="app" class="flex min-h-screen flex-col">
    <Navbar />
    <GlobalDialog />

    <main class="grow">
      <RouterView />
    </main>
    <Footer />
  </div>
</template>
