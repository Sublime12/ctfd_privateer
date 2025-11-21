<script setup lang="ts">
import {
  useFetchTimelineScoreboardQuery,
  useFetchUsersPointsQuery,
} from '@/components/scoreboards/composables/scoreboards';
import ScoreboardTable from '@/components/scoreboards/ScoreboardTable.vue';
import ScoreboardTimeline from '@/components/scoreboards/ScoreboardTimeline.vue';
import { watchEffect } from 'vue';
</script>

<template>
  <div class="mb-16 bg-zinc-100 py-24 text-center text-4xl font-bold">
    <h1>Classement</h1>
  </div>

  <div class="flex justify-center">
    <div class="mb-8 w-full max-w-6xl">
      <ScoreboardTimeline />
      <ScoreboardTable />
    </div>
  </div>
</template>

<style scoped></style>
