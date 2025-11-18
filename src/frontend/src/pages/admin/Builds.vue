<script lang="ts" setup>
import { ref } from 'vue';
import { Badge } from '@/components/ui/badge';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';

const builds = ref([
  {
    id: 'b1',
    challenge: 'web-login',
    status: 'success',
    tag: 'web-login:latest',
    finishedAt: 'il y a 2 min',
    duration: '42s',
  },
  {
    id: 'b2',
    challenge: 'pwn-me',
    status: 'failed',
    tag: 'pwn-me:latest',
    finishedAt: 'il y a 10 min',
    duration: '5s',
  },
  {
    id: 'b3',
    challenge: 'crypto-easy',
    status: 'success',
    tag: 'crypto-easy:2025.1',
    finishedAt: 'il y a 20 min',
    duration: '31s',
  },
]);
</script>

<template>
  <div class="flex flex-col gap-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-xl leading-tight font-semibold">Builds</h1>
        <p class="text-muted-foreground text-sm">
          Inspecter la file d’attente, les builds en cours et les résultats récents.
        </p>
      </div>
    </div>

    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>ID du build</TableHead>
          <TableHead>Challenge</TableHead>
          <TableHead>Tag</TableHead>
          <TableHead>Statut</TableHead>
          <TableHead>Durée</TableHead>
          <TableHead>Terminé</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        <TableRow v-for="build in builds" :key="build.id">
          <TableCell class="font-mono text-xs">
            {{ build.id }}
          </TableCell>
          <TableCell>
            {{ build.challenge }}
          </TableCell>
          <TableCell class="font-mono text-xs">
            {{ build.tag }}
          </TableCell>
          <TableCell>
            <Badge
              v-if="build.status === 'success'"
              variant="outline"
              class="border-emerald-500 text-emerald-600"
            >
              succès
            </Badge>
            <Badge v-else variant="outline" class="border-destructive text-destructive">
              échec
            </Badge>
          </TableCell>
          <TableCell>
            {{ build.duration }}
          </TableCell>
          <TableCell>
            {{ build.finishedAt }}
          </TableCell>
        </TableRow>
      </TableBody>
    </Table>
  </div>
</template>
