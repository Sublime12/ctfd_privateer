<script setup lang="ts">
import type { Challenge } from '@/components/challenges/composables/challenges';
import { toRefs } from 'vue';


const props = defineProps<{challenge: Challenge}>();
const { challenge } = toRefs(props);
</script>

<template>
  <div class="h-60 w-[400px] bg-[#2E78A7] rounded-2xl flex justify-center items-center">
    <div class="flex flex-col items-center">
      <span class="text-2xl text-white font-barlow font-bold">{{ challenge.title }}</span>
      <span class="text-white">{{ challenge.points }} points</span>
    </div>
  </div>
</template>