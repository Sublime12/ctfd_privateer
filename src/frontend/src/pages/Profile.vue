<script setup lang="ts">
import { useMe } from '@/core/auth';

const { data: me } = useMe();
</script>

<template>
  <div class="bg-zinc-100 py-24 text-center">
    <h1 class="text-4xl font-bold">{{ me?.username }}</h1>
    <div class="mt-2 text-2xl text-zinc-800"><span class="text-3xl">nth</span> place</div>
    <div class="text-2xl text-zinc-800"><span class="text-3xl">0</span> points</div>
  </div>
  <div></div>
</template>
