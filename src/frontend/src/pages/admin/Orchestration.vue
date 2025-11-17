<script lang="ts" setup>
import { ref } from 'vue';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

const workers = ref([
  { id: 'worker-build-1', type: 'build', status: 'online', queueSize: 1 },
  { id: 'worker-instance-1', type: 'instance', status: 'online', queueSize: 0 },
]);

const startingInstances = ref([
  { id: 'inst-101', challenge: 'web-login', team: 'Team Alpha', status: 'pulling image' },
]);

const runningInstances = ref([
  {
    id: 'inst-102',
    challenge: 'crypto-easy',
    team: 'Team Omega',
    url: 'https://ctf.local/i/inst-102',
    uptime: '3m',
  },
  {
    id: 'inst-103',
    challenge: 'pwn-me',
    team: 'Team Beta',
    url: 'https://ctf.local/i/inst-103',
    uptime: '9m',
  },
]);
</script>

<template>
  <div class="flex flex-col gap-6">
    <div class="flex items-center justify-between gap-2">
      <div>
        <h1 class="text-xl leading-tight font-semibold">Orchestration</h1>
        <p class="text-muted-foreground text-sm">
          Upload des Dockerfile, builds et monitor les workers et instances.
        </p>
      </div>
      <div class="flex gap-2">
        <Button size="sm" variant="outline"> Restart les workers </Button>
        <Button size="sm" variant="default"> Upload dockerfile </Button>
      </div>
    </div>

    <div class="grid gap-4 md:grid-cols-3">
      <Card>
        <CardHeader class="pb-2">
          <CardDescription>Workers online</CardDescription>
          <CardTitle class="text-2xl">
            {{ workers.length }}
          </CardTitle>
        </CardHeader>
      </Card>
      <Card>
        <CardHeader class="pb-2">
          <CardDescription>Starting instances</CardDescription>
          <CardTitle class="text-2xl">
            {{ startingInstances.length }}
          </CardTitle>
        </CardHeader>
      </Card>
      <Card>
        <CardHeader class="pb-2">
          <CardDescription>Running instances</CardDescription>
          <CardTitle class="text-2xl">
            {{ runningInstances.length }}
          </CardTitle>
        </CardHeader>
      </Card>
    </div>

    <Tabs default-value="instances" class="flex flex-col gap-4">
      <TabsList class="w-fit">
        <TabsTrigger value="instances"> Instances </TabsTrigger>
        <TabsTrigger value="workers"> Workers </TabsTrigger>
      </TabsList>

      <TabsContent value="instances" class="flex flex-col gap-4">
        <Card>
          <CardHeader>
            <CardTitle class="text-sm">Starting instances</CardTitle>
            <CardDescription>Instances currently being created by workers.</CardDescription>
          </CardHeader>
          <CardContent class="space-y-2">
            <div
              v-for="inst in startingInstances"
              :key="inst.id"
              class="flex items-center justify-between rounded-lg border px-3 py-2 text-sm"
            >
              <div>
                <p class="font-medium">{{ inst.challenge }}</p>
                <p class="text-muted-foreground text-xs">
                  {{ inst.team }}
                </p>
              </div>
              <Badge variant="outline">
                {{ inst.status }}
              </Badge>
            </div>
            <p v-if="startingInstances.length === 0" class="text-muted-foreground text-xs">
              No instances starting.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle class="text-sm">Running instances</CardTitle>
            <CardDescription>Instances currently running for teams.</CardDescription>
          </CardHeader>
          <CardContent class="space-y-2">
            <div
              v-for="inst in runningInstances"
              :key="inst.id"
              class="flex items-center justify-between rounded-lg border px-3 py-2 text-sm"
            >
              <div>
                <p class="font-medium">{{ inst.challenge }}</p>
                <p class="text-muted-foreground text-xs">
                  {{ inst.team }}
                </p>
              </div>
              <div class="flex items-center gap-3">
                <div class="text-right">
                  <a
                    :href="inst.url"
                    target="_blank"
                    rel="noreferrer"
                    class="block text-xs text-blue-600 underline"
                  >
                    Open instance
                  </a>
                  <p class="text-muted-foreground text-xs">Uptime: {{ inst.uptime }}</p>
                </div>
                <Button size="icon" variant="outline" class="h-7 w-7 text-xs"> × </Button>
              </div>
            </div>
            <p v-if="runningInstances.length === 0" class="text-muted-foreground text-xs">
              No running instances.
            </p>
          </CardContent>
        </Card>
      </TabsContent>

      <TabsContent value="workers" class="flex flex-col gap-4">
        <Card>
          <CardHeader>
            <CardTitle class="text-sm">Workers</CardTitle>
            <CardDescription>Build and instance workers with their queue sizes.</CardDescription>
          </CardHeader>
          <CardContent class="space-y-2">
            <div
              v-for="worker in workers"
              :key="worker.id"
              class="flex items-center justify-between rounded-lg border px-3 py-2 text-sm"
            >
              <div>
                <p class="font-medium">{{ worker.id }}</p>
                <p class="text-muted-foreground text-xs">Type: {{ worker.type }}</p>
              </div>
              <div class="text-right">
                <Badge
                  variant="outline"
                  :class="
                    worker.status === 'online'
                      ? 'border-emerald-500 text-emerald-600'
                      : 'border-destructive text-destructive'
                  "
                >
                  {{ worker.status }}
                </Badge>
                <p class="text-muted-foreground text-xs">Queue: {{ worker.queueSize }}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </TabsContent>
    </Tabs>
  </div>
</template>
