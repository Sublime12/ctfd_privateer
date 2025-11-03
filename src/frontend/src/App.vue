<script setup lang="ts">
import { ref } from 'vue'
import { getPath, ROUTENAME } from '@/router'

const open = ref(false)
</script>

<template>
  <RouterView />
  
</template>
