<script setup lang="ts">
import { ref, computed } from 'vue'
const open = ref(false)
const label = computed(() => (open.value ? 'open menu':'close menu'))
const toggle = () => {
  open.value = !open.value
} 
</script>

<template>
  <button
    type="button"
    :aria-pressed="open"
    :aria-label="label"
    @click="toggle"
    class="w-14 h-14 p-2 inline-flex flex-col justify-center rounded-full bg-gray-400 hover:bg-gray-800 transition-colors cursor-pointer"
    >

    <svg
        viewBox="0 0 29 29"
        class="block h-10 w-10 stroke-white transition-transform duration-200 ease-in-out
             origin-center transform-fill"
        stroke-linecap="round"
        fill="none"
        stroke="white"
        stroke-width="2"
        :class="open ? '-rotate-90' : 'rotate-0'"
    >   
        <line x1="2.5" y1="11.5" x2="26.5" y2="11.5" />
        <line x1="2.5" y1="17.5" x2="26.5" y2="17.5" />
    </svg>

  </button>
</template>

<style>

</style>