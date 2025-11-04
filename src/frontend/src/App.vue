<script setup lang="ts">
import GlobalDialog from '@/components/dialogs/GlobalDialog.vue';
import Navbar from '@/components/Navbar.vue';

</script>

<template>
  <div id="app">
    <Navbar />
    <GlobalDialog />
    <RouterView />
    

  </div>
</template>
