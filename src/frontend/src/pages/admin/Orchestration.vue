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
          Upload de Dockerfile, builds et surveillance des workers et instances.
        </p>
      </div>
      <div class="flex gap-2">
        <Button size="sm" variant="outline"> Redémarrer les workers </Button>
        <Button size="sm" variant="default"> Uploader un Dockerfile </Button>
      </div>
    </div>

    <div class="grid gap-4 md:grid-cols-3">
      <Card>
        <CardHeader class="pb-2">
          <CardDescription>Workers en ligne</CardDescription>
          <CardTitle class="text-2xl">
            {{ workers.length }}
          </CardTitle>
        </CardHeader>
      </Card>
      <Card>
        <CardHeader class="pb-2">
          <CardDescription>Instances en démarrage</CardDescription>
          <CardTitle class="text-2xl">
            {{ startingInstances.length }}
          </CardTitle>
        </CardHeader>
      </Card>
      <Card>
        <CardHeader class="pb-2">
          <CardDescription>Instances en cours d’exécution</CardDescription>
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
            <CardTitle class="text-sm">Instances en démarrage</CardTitle>
            <CardDescription>Instances actuellement créées par les workers.</CardDescription>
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
              Aucune instance en démarrage.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle class="text-sm">Instances en cours d’exécution</CardTitle>
            <CardDescription>Instances actuellement actives pour les équipes.</CardDescription>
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
                    Ouvrir l’instance
                  </a>
                  <p class="text-muted-foreground text-xs">Uptime : {{ inst.uptime }}</p>
                </div>
                <Button size="icon" variant="outline" class="h-7 w-7 text-xs"> × </Button>
              </div>
            </div>
            <p v-if="runningInstances.length === 0" class="text-muted-foreground text-xs">
              Aucune instance en cours d’exécution.
            </p>
          </CardContent>
        </Card>
      </TabsContent>

      <TabsContent value="workers" class="flex flex-col gap-4">
        <Card>
          <CardHeader>
            <CardTitle class="text-sm">Workers</CardTitle>
            <CardDescription
              >Workers de build et d’instances avec leur taille de file.</CardDescription
            >
          </CardHeader>
          <CardContent class="space-y-2">
            <div
              v-for="worker in workers"
              :key="worker.id"
              class="flex items-center justify-between rounded-lg border px-3 py-2 text-sm"
            >
              <div>
                <p class="font-medium">{{ worker.id }}</p>
                <p class="text-muted-foreground text-xs">Type : {{ worker.type }}</p>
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
                <p class="text-muted-foreground text-xs">File : {{ worker.queueSize }}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </TabsContent>
    </Tabs>
  </div>
</template>
