<script setup lang="ts">
import { toRefs } from 'vue';
import { useFetchUsersPointsQuery, UserPoints } from './composables/scoreboards';
import { Table, TableBody, TableCaption, TableHead, TableHeader } from '../ui/table';
import TableRow from '../ui/table/TableRow.vue';
import TableCell from '../ui/table/TableCell.vue';

const { data: usersWithPoints, isFetching, isError } = useFetchUsersPointsQuery();
</script>
<template>
  <div v-if="isFetching">Chargement des scores...</div>
  <div v-else-if="isError">Erreurs lors du chargement des scores</div>
  <Table v-else>
    <TableCaption>Les points de tous les utilisateurs</TableCaption>
    <TableHeader>
      <TableRow>
        <TableHead> Utilisateurs </TableHead>
        <TableHead> Points </TableHead>
      </TableRow>
    </TableHeader>
    <TableBody class="text-lg">
      <TableRow v-for="user in usersWithPoints" :key="user.id">
        <TableCell class="font-medium">
          {{ user.username }}
        </TableCell>
        <TableCell>
          {{ user.total_points }}
        </TableCell>
      </TableRow>
    </TableBody>
  </Table>
</template>
