<script setup lang="ts">
import { ref } from 'vue'
import Navbar from '@/components/Navbar.vue'
import OneChallenge from './components/OneChallenge.vue'
import { getPath, ROUTENAME } from '@/router'

const open = ref(false)
</script>

<template>
  <RouterLink :to="getPath(ROUTENAME.LIST_CHALLENGE)">Go to Challenges</RouterLink>
  <RouterView />
</template>
