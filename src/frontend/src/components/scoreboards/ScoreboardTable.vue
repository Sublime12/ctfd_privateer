<script setup lang="ts">
import { toRefs } from 'vue';
import { UserPoints } from './composables/scoreboards';
import { Table, TableBody, TableCaption, TableHead, TableHeader } from '../ui/table';
import TableRow from '../ui/table/TableRow.vue';
import TableCell from '../ui/table/TableCell.vue';

const props = defineProps<{ usersWithPoints: UserPoints[] }>();
const { usersWithPoints } = toRefs(props);
</script>
<template>
  <Table>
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
