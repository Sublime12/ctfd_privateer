<script setup lang="ts">
import Navbar from '@/components/Navbar.vue'

const links = [
  { label: 'Home', to: '/' },
  { label: 'Challenges', to: '/challenges' },
  { label: 'Scoreboard', to: '/scoreboard' },
  { label: 'Docs', to: 'https://example.com/docs', external: true },
]
</script>

<template>
  <Navbar brand="Privateer" :nav="links" />
  <main class="mx-auto max-w-7xl p-6">
    <h1 class="text-2xl font-bold text-gray-900">Hello Tailwind + TS + Vue</h1>
    <p class="mt-2 text-gray-700">
     
    </p>
  </main>
</template>