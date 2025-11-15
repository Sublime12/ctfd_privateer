<script setup lang="ts">
import { useFetchUsersPointsQuery } from '@/components/scoreboards/composables/scoreboards';
import ScoreboardTable from '@/components/scoreboards/ScoreboardTable.vue';

const { data: usersWithPoints, isFetching, isError } = useFetchUsersPointsQuery();
</script>

<template>
  <div class="mb-16 bg-zinc-100 py-24 text-center text-4xl font-bold">
    <h1>Classement</h1>
  </div>

  <div v-if="isFetching">Chargement des scores...</div>
  <div v-else-if="isError">Erreurs lors du chargement des scores</div>
  <div v-else class="flex justify-center">
    <div class="mb-8 w-full max-w-6xl">
      <ScoreboardTable :usersWithPoints="usersWithPoints!" />
    </div>
  </div>
</template>

<style scoped></style>
