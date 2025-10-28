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
    <h1 class="titre-h1">Texte H1</h1>
    <p class="texte_p">
     texte p
    </p>

    <ul class="footer_btn">
      <li><button>Button Footer</button></li>
      <li><button>Button Footer</button></li>
      <li><button>Button Footer</button></li>
    </ul>

    <span class="flex justify-around">
    <div class="bg-bluedark h-10 w-3xs"></div>
    <div class="bg-bleulight h-10 w-3xs"></div>
    <div class="bg-bleu h-10 w-3xs"></div>
    </span>
  </main>
</template>