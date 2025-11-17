<script lang="ts" setup>
import { ref, computed } from 'vue';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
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

const search = ref('');
const challenges = ref([
  { id: 1, name: 'web-login', category: 'Web', published: true, lastBuildStatus: 'success' },
  { id: 2, name: 'pwn-me', category: 'Pwn', published: false, lastBuildStatus: 'failed' },
  { id: 3, name: 'crypto-easy', category: 'Crypto', published: true, lastBuildStatus: 'success' },
]);

const filteredChallenges = computed(() =>
  challenges.value.filter((challenge) =>
    challenge.name.toLowerCase().includes(search.value.toLowerCase()),
  ),
);
</script>

<template>
  <div class="flex flex-col gap-6">
    <div class="flex items-center justify-between gap-2">
      <div>
        <h1 class="text-xl leading-tight font-semibold">Challenges</h1>
        <p class="text-muted-foreground text-sm">
          Manage challenge metadata, Dockerfiles and builds.
        </p>
      </div>
      <Button size="sm"> New challenge </Button>
    </div>

    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Name</TableHead>
          <TableHead>Category</TableHead>
          <TableHead>Published</TableHead>
          <TableHead>Last build</TableHead>
          <TableHead class="text-right">Actions</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        <TableRow v-for="challenge in filteredChallenges" :key="challenge.id">
          <TableCell class="font-medium">
            {{ challenge.name }}
          </TableCell>
          <TableCell>
            {{ challenge.category }}
          </TableCell>
          <TableCell>
            <Badge v-if="challenge.published" variant="default"> Published </Badge>
            <Badge v-else variant="outline"> Draft </Badge>
          </TableCell>
          <TableCell>
            <Badge
              v-if="challenge.lastBuildStatus === 'success'"
              variant="outline"
              class="border-emerald-500 text-emerald-600"
            >
              success
            </Badge>
            <Badge v-else variant="outline" class="border-destructive text-destructive">
              failed
            </Badge>
          </TableCell>
          <TableCell class="text-right">
            <Button size="sm" variant="ghost" class="text-xs"> Edit </Button>
          </TableCell>
        </TableRow>
      </TableBody>
    </Table>
  </div>
</template>
