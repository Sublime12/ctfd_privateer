<script setup lang="ts">
import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { LineChart } from '@/components/ui/chart-line';
import { DonutChart } from '@/components/ui/chart-donut';
import { summary, useMe, teamSummary } from '@/core/auth';
import { useQuery } from '@tanstack/vue-query';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

const { data: me } = useMe();
const { data, isSuccess } = useQuery({
  queryKey: ['summary'],
  queryFn: summary,
});

const { data: teamData, isSuccess: isSuccessTeam } = useQuery({
  queryKey: ['summary-team'],
  queryFn: teamSummary,
});

const ordinal = (n?: number | null) => {
  if (!n) return '-';
  if (n === 1) return '1er';
  return `${n}e`;
};
</script>

<template>
  <Tabs class="" default-value="user">
    <TabsList class="absolute top-4 left-4">
      <TabsTrigger value="user">Moi</TabsTrigger>
      <TabsTrigger v-if="!!me?.team" value="team">Mon Équipe</TabsTrigger>
    </TabsList>
    <TabsContent value="user">
      <div class="bg-muted py-24 text-center">
        <h1 class="text-4xl font-bold">{{ me?.username }}</h1>
        <div class="mt-2 text-2xl text-zinc-800">
          <span class="text-3xl">{{ ordinal(data?.rank) }}</span> place
        </div>
        <div class="text-2xl text-zinc-800">
          <span class="text-3xl">{{ data?.points }}</span> points
        </div>
      </div>
      <div class="mx-auto max-w-3xl">
        <h2 class="mt-8 text-xl font-bold">Solves</h2>
        <div class="mx-auto mt-8 flex items-center justify-center">
          <div>
            <h2 class="text-center font-medium">Pourcentage de solve</h2>
            <div v-if="isSuccess && data?.points != 0">
              <DonutChart
                class="mt-4"
                index="name"
                :category="'total'"
                :data="data!.data"
                :type="'pie'"
                :colors="['var(--color-red-300)', 'var(--color-teal-400)']"
              />
            </div>
          </div>
        </div>
        <div class="mt-8 mb-4">Challenge</div>
        <Table class="mb-8">
          <TableCaption>Les challenges réussis par l'utilisateur</TableCaption>
          <TableHeader>
            <TableRow>
              <TableHead> Challenge </TableHead>
              <TableHead> Value </TableHead>
              <TableHead class="text-right"> Time </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            <TableRow v-for="solve in data?.solves" :key="solve.id">
              <TableCell class="font-medium">
                {{ solve.challenge }}
              </TableCell>
              <TableCell>
                {{ solve.points }}
              </TableCell>
              <TableCell class="text-right"> {{ solve.time }} </TableCell>
            </TableRow>
          </TableBody>
        </Table>
      </div>
    </TabsContent>
    <TabsContent value="team">
      <div class="bg-muted py-24 text-center">
        <h1 class="text-4xl font-bold">{{ me?.team }}</h1>
        <div class="mt-2 text-2xl text-zinc-800">
          <span class="text-3xl">{{ ordinal(teamData?.rank) }}</span> place
        </div>
        <div class="text-2xl text-zinc-800">
          <span class="text-3xl">{{ teamData?.points }}</span> points
        </div>
      </div>
      <div class="mx-auto max-w-3xl">
        <h2 class="mt-8 text-xl font-bold">Solves</h2>
        <div class="mx-auto mt-8 flex items-center justify-center">
          <div>
            <h2 class="text-center font-medium">Pourcentage de solve</h2>
            <div v-if="isSuccessTeam && teamData?.points != 0">
              <DonutChart
                class="mt-4"
                index="name"
                :category="'total'"
                :data="teamData!.data"
                :type="'pie'"
                :colors="['var(--color-red-300)', 'var(--color-teal-400)']"
              />
            </div>
          </div>
        </div>
        <div class="mt-8 mb-4">Challenge</div>
        <Table class="mb-8">
          <TableCaption>Les challenges réussis par l'équipe</TableCaption>
          <TableHeader>
            <TableRow>
              <TableHead> Challenge </TableHead>
              <TableHead> Value </TableHead>
              <TableHead class="text-right"> Time </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            <TableRow v-for="solve in teamData?.solves" :key="solve.id">
              <TableCell class="font-medium">
                {{ solve.challenge }}
              </TableCell>
              <TableCell>
                {{ solve.points }}
              </TableCell>
              <TableCell class="text-right"> {{ solve.time }} </TableCell>
            </TableRow>
          </TableBody>
        </Table>
      </div>
    </TabsContent>
  </Tabs>
</template>
