<script lang="ts" setup>
import { ref } from 'vue';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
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
    finishedAt: '2m ago',
    duration: '42s',
  },
  {
    id: 'b2',
    challenge: 'pwn-me',
    status: 'failed',
    tag: 'pwn-me:latest',
    finishedAt: '10m ago',
    duration: '5s',
  },
  {
    id: 'b3',
    challenge: 'crypto-easy',
    status: 'success',
    tag: 'crypto-easy:2025.1',
    finishedAt: '20m ago',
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
          Inspect build queue, running builds and recent results.
        </p>
      </div>
    </div>

    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Build ID</TableHead>
          <TableHead>Challenge</TableHead>
          <TableHead>Tag</TableHead>
          <TableHead>Status</TableHead>
          <TableHead>Duration</TableHead>
          <TableHead>Finished</TableHead>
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
              success
            </Badge>
            <Badge v-else variant="outline" class="border-destructive text-destructive">
              failed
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
