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
import { summary, useMe } from '@/core/auth';
import { useQuery } from '@tanstack/vue-query';

const { data: me } = useMe();
const { data, isSuccess } = useQuery({
  queryKey: ['summary'],
  queryFn: summary,
});

const ordinal = (n?: number | null) => {
  if (!n) return '-';
  if (n === 1) return '1er';
  return `${n}e`;
};
</script>

<template>
  <div class="bg-zinc-100 py-24 text-center">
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
    <div class="">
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
  </div>
</template>
