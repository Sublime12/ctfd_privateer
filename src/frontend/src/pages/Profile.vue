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
import { DonutChart } from '@/components/ui/chart-donut';
import { useMe } from '@/core/auth';

const { data: me } = useMe();
const data = [
  {
    name: 'Fail',
    total: 1,
  },
  {
    name: 'Solve',
    total: 1,
  },
];

const solves = [
  {
    id: 0,
    challenge: 'Hello World',
    points: 50,
    time: '2 days ago',
  },
  {
    id: 1,
    challenge: 'Pwn easy',
    points: 100,
    time: '2 days ago',
  },
];
</script>

<template>
  <div class="bg-zinc-100 py-24 text-center">
    <h1 class="text-4xl font-bold">{{ me?.username }}</h1>
    <div class="mt-2 text-2xl text-zinc-800"><span class="text-3xl">nth</span> place</div>
    <div class="text-2xl text-zinc-800"><span class="text-3xl">0</span> points</div>
  </div>
  <div class="mx-auto max-w-3xl">
    <h2 class="mt-8 text-xl font-bold">Solves</h2>
    <div class="">
      <div class="mx-auto mt-8 flex items-center justify-center">
        <div>
          <h2 class="text-center font-medium">Pourcentage de solve</h2>
          <DonutChart
            class="mt-4"
            index="name"
            :category="'total'"
            :data="data"
            :type="'pie'"
            :colors="['var(--color-red-300)', 'var(--color-teal-400)']"
          />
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
          <TableRow v-for="solve in solves" :key="solve.id">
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
  <div></div>
</template>
