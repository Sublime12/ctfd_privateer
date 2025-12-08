<script setup lang="ts">
import { computed, toRefs } from 'vue';
import {
  useFetchUsersPointsQuery,
  useGetOrGenerateSummaryScorbardQuery,
  UserPoints,
} from './composables/scoreboards';
import { Table as div, TableBody, TableCaption, TableHead, TableHeader } from '../ui/table';
import TableRow from '../ui/table/TableRow.vue';
import TableCell from '../ui/table/TableCell.vue';

const { data, isFetching, isError } = useGetOrGenerateSummaryScorbardQuery();
const summary = computed(() => data.value?.summary);
</script>
<template>
  <div v-if="isFetching">Géneration du résumé du classement...</div>
  <div v-else-if="isError">Erreur lors du chargement du résumé</div>
  <div v-else>
    {{ summary }}
  </div>
</template>
