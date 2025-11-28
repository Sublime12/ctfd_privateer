<script lang="ts" setup>
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';

const stats = [
  { label: 'Instances actives', value: '12' },
  { label: 'Builds dans la dernière heure', value: '7' },
];
</script>

<template>
  <div class="flex flex-col gap-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-xl leading-tight font-semibold">Dashboard</h1>
        <p class="text-muted-foreground text-sm">Tous ce qu'il faut pour l'orchestration.</p>
      </div>
    </div>

    <div class="grid gap-4 md:grid-cols-2">
      <Card v-for="stat in stats" :key="stat.label">
        <CardHeader class="pb-2">
          <CardDescription>{{ stat.label }}</CardDescription>
          <CardTitle class="text-2xl">{{ stat.value }}</CardTitle>
        </CardHeader>
      </Card>
    </div>

    <div class="grid gap-4 lg:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle class="text-sm">Builds récent</CardTitle>
          <CardDescription>Les builds dans la dernière heure.</CardDescription>
        </CardHeader>
        <CardContent>
          <ul class="space-y-2 text-sm">
            <li class="flex items-center justify-between">
              <span>web-login</span>
              <span class="text-muted-foreground text-xs"
                ><span class="text-green-600">success</span> • il y a 2m</span
              >
            </li>
            <Separator />
            <li class="flex items-center justify-between">
              <span>pwn-me</span>
              <span class="text-muted-foreground text-xs"
                ><span class="text-red-600">failed</span> • il y a 10m</span
              >
            </li>
          </ul>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle class="text-sm">Active instances</CardTitle>
          <CardDescription>Teams with running challenge instances.</CardDescription>
        </CardHeader>
        <CardContent>
          <ul class="space-y-2 text-sm">
            <li class="flex items-center justify-between">
              <span>Team Alpha • web-login</span>
              <span class="text-muted-foreground text-xs">3m uptime</span>
            </li>
            <Separator />
            <li class="flex items-center justify-between">
              <span>Team Omega • crypto-easy</span>
              <span class="text-muted-foreground text-xs">7m uptime</span>
            </li>
          </ul>
        </CardContent>
      </Card>
    </div>
  </div>
</template>
