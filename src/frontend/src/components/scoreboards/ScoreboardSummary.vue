<script setup lang="ts">
import { computed } from 'vue';
import { useGetOrGenerateSummaryScorbardQuery } from './composables/scoreboards';

const { data, isFetching, isError } = useGetOrGenerateSummaryScorbardQuery();
const summary = computed(() => data.value?.summary);
</script>
<template>
  <div v-if="isFetching">Géneration du résumé du classement...</div>
  <div v-else-if="isError">Erreur lors du chargement du résumé</div>
  <div v-else>
    <div class="max-w-80 rounded border-2 border-yellow-500 px-2 text-yellow-500">
      Ai generated content can be wrong!!!
    </div>
    <div>
      {{ summary }}
    </div>
  </div>
</template>
