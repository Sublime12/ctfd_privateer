<script setup lang="ts">
import {
  useFetchTimelineScoreboardQuery,
  useFetchUsersPointsQuery,
} from '@/components/scoreboards/composables/scoreboards';
import ScoreboardTable from '@/components/scoreboards/ScoreboardTable.vue';
import ScoreboardTimeline from '@/components/scoreboards/ScoreboardTimeline.vue';
import ScoreboardSummary from '@/components/scoreboards/ScoreboardSummary.vue';
import { watchEffect } from 'vue';
</script>

<template>
  <div class="bg-muted mb-16 py-24 text-center text-4xl font-bold">
    <h1>Classement</h1>
  </div>

  <div class="flex justify-center">
    <div class="mb-8 w-full max-w-6xl">
      <ScoreboardTimeline />
      <ScoreboardSummary class="mb-8" />
      <ScoreboardTable />
    </div>
  </div>
</template>

<style scoped></style>
