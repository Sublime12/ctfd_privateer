<script lang="ts" setup>
import { computed } from 'vue';
import { useQuery } from '@tanstack/vue-query';
import api from '@/core/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Separator } from '@/components/ui/separator';
import { Badge } from '@/components/ui/badge';

type DashboardStats = {
  active_instances: number;
  builds_last_hour: number;
  builds_last_24h: number;
};

type RecentBuild = {
  id: number;
  challenge_name: string;
  status: string;
  finished_at: string | null;
};

type RunningInstance = {
  id: number;
  challenge_name: string;
  user_label: string;
  uptime_seconds: number;
};

type DashboardResponse = {
  stats: DashboardStats;
  recent_builds: RecentBuild[];
  running_instances: RunningInstance[];
};

const dashboardQuery = useQuery({
  queryKey: ['orchestration-dashboard'],
  queryFn: async () => {
    const res = await api.get<DashboardResponse>('/orchestrations/dashboard');
    return res.data;
  },
});

const statsCards = computed(() => {
  const s = dashboardQuery.data.value?.stats;
  if (!s) {
    return [
      { label: 'Instances actives', value: '–' },
      { label: 'Builds dans la dernière heure', value: '–' },
      { label: 'Builds dans les 24h', value: '–' },
    ];
  }
  return [
    { label: 'Instances actives', value: String(s.active_instances) },
    { label: 'Builds dans la dernière heure', value: String(s.builds_last_hour) },
    { label: 'Builds dans les 24 dernières heures', value: String(s.builds_last_24h) },
  ];
});

const recentBuilds = computed(() => dashboardQuery.data.value?.recent_builds ?? []);
const runningInstances = computed(() => dashboardQuery.data.value?.running_instances ?? []);
const isLoading = computed(() => dashboardQuery.isLoading.value);

function formatBuildStatus(status: string) {
  if (status === 'success') return 'success';
  if (status === 'failed') return 'failed';
  return status;
}

function buildStatusClass(status: string) {
  if (status === 'success') return 'text-emerald-600';
  if (status === 'failed') return 'text-destructive';
  return 'text-muted-foreground';
}

function formatAgo(iso: string | null) {
  if (!iso) return '';
  const ts = new Date(iso).getTime();
  const diffMs = Date.now() - ts;
  const minutes = Math.floor(diffMs / 60000);
  if (minutes < 1) return 'à l’instant';
  if (minutes < 60) return `il y a ${minutes}m`;
  const hours = Math.floor(minutes / 60);
  const restMinutes = minutes % 60;
  if (hours < 24) {
    if (restMinutes === 0) return `il y a ${hours}h`;
    return `il y a ${hours}h ${restMinutes}m`;
  }
  const days = Math.floor(hours / 24);
  return `il y a ${days}j`;
}

function formatUptime(seconds: number) {
  if (seconds <= 0) return '<1m';
  const minutes = Math.floor(seconds / 60);
  if (minutes < 1) return '<1m';
  if (minutes < 60) return `${minutes}m`;
  const hours = Math.floor(minutes / 60);
  const restMinutes = minutes % 60;
  if (restMinutes === 0) return `${hours}h`;
  return `${hours}h ${restMinutes}m`;
}
</script>

<template>
  <div class="flex flex-col gap-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-xl leading-tight font-semibold">Dashboard</h1>
        <p class="text-muted-foreground text-sm">
          Vue d’ensemble de l’orchestration: builds et instances.
        </p>
      </div>
    </div>

    <div class="grid gap-4 md:grid-cols-3">
      <Card v-for="stat in statsCards" :key="stat.label">
        <CardHeader class="pb-2">
          <CardDescription>{{ stat.label }}</CardDescription>
          <CardTitle class="text-2xl">
            <span v-if="isLoading">…</span>
            <span v-else>{{ stat.value }}</span>
          </CardTitle>
        </CardHeader>
      </Card>
    </div>

    <div class="grid gap-4 lg:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle class="text-sm">Builds récents</CardTitle>
          <CardDescription>Les derniers builds terminés.</CardDescription>
        </CardHeader>
        <CardContent>
          <div v-if="isLoading" class="text-muted-foreground text-xs">Chargement des builds…</div>

          <ul v-else-if="recentBuilds.length" class="space-y-2 text-sm">
            <li
              v-for="build in recentBuilds"
              :key="build.id"
              class="flex items-center justify-between"
            >
              <div class="flex flex-col">
                <span>{{ build.challenge_name }}</span>
                <span class="text-muted-foreground text-xs"> Build #{{ build.id }} </span>
              </div>
              <div class="text-muted-foreground flex items-center gap-2 text-xs">
                <span :class="buildStatusClass(build.status)">
                  {{ formatBuildStatus(build.status) }}
                </span>
                <span>• {{ formatAgo(build.finished_at) }}</span>
              </div>
            </li>
          </ul>

          <p v-else class="text-muted-foreground text-xs">Aucun build récent pour le moment.</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle class="text-sm">Instances actives</CardTitle>
          <CardDescription>Instances actuellement en cours d’exécution.</CardDescription>
        </CardHeader>
        <CardContent>
          <div v-if="isLoading" class="text-muted-foreground text-xs">
            Chargement des instances…
          </div>

          <ul v-else-if="runningInstances.length" class="space-y-2 text-sm">
            <li
              v-for="inst in runningInstances"
              :key="inst.id"
              class="flex items-center justify-between"
            >
              <div class="flex flex-col">
                <span>{{ inst.user_label }} • {{ inst.challenge_name }}</span>
                <span class="text-muted-foreground text-xs"> Instance #{{ inst.id }} </span>
              </div>
              <span class="text-muted-foreground text-xs">
                {{ formatUptime(inst.uptime_seconds) }} uptime
              </span>
            </li>
          </ul>

          <p v-else class="text-muted-foreground text-xs">Aucune instance active pour le moment.</p>
        </CardContent>
      </Card>
    </div>
  </div>
</template>
