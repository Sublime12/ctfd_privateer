<script lang="ts" setup>
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';

const stats = [
  { label: 'Workers online', value: '3' },
  { label: 'Active instances', value: '12' },
  { label: 'Builds last hour', value: '7' },
];
</script>

<template>
  <div class="flex flex-col gap-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-xl leading-tight font-semibold">Dashboard</h1>
        <p class="text-muted-foreground text-sm">Overview of builds, instances and workers.</p>
      </div>
    </div>

    <div class="grid gap-4 md:grid-cols-3">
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
          <CardTitle class="text-sm">Recent builds</CardTitle>
          <CardDescription>Latest build activity across challenges.</CardDescription>
        </CardHeader>
        <CardContent>
          <ul class="space-y-2 text-sm">
            <li class="flex items-center justify-between">
              <span>web-login</span>
              <span class="text-muted-foreground text-xs">success • 2m ago</span>
            </li>
            <Separator />
            <li class="flex items-center justify-between">
              <span>pwn-me</span>
              <span class="text-muted-foreground text-xs">failed • 10m ago</span>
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
