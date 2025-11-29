<script lang="ts" setup>
import { computed, ref } from 'vue';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { RouterLink } from 'vue-router';
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query';
import api from '@/core/api';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from '@/components/ui/alert-dialog';

type OrchestrationSummary = {
  id: number;
  challenge_id: number;
  challenge_name: string;
  builds_count: number;
  active_build_status: string | null;
  mode: 'global' | 'per_user';
  global_instance_id: number | null;
  global_instance_host: string | null;
};

const orchestrationSummaryQuery = useQuery({
  queryKey: ['orchestration-summary'],
  queryFn: async () => {
    const res = await api.get<OrchestrationSummary[]>('/orchestrations/summary');
    return res.data;
  },
});

const totalOrchestrations = computed(() => orchestrationSummaryQuery.data.value?.length ?? 0);

const totalBuilds = computed(
  () => orchestrationSummaryQuery.data.value?.reduce((sum, o) => sum + o.builds_count, 0) ?? 0,
);

const activeSuccess = computed(
  () =>
    orchestrationSummaryQuery.data.value?.filter((o) => o.active_build_status === 'success')
      .length ?? 0,
);

const activeFailed = computed(
  () =>
    orchestrationSummaryQuery.data.value?.filter((o) => o.active_build_status === 'failed')
      .length ?? 0,
);

const activePending = computed(
  () =>
    orchestrationSummaryQuery.data.value?.filter(
      (o) =>
        o.active_build_status !== null &&
        o.active_build_status !== 'success' &&
        o.active_build_status !== 'failed',
    ).length ?? 0,
);

const globalOrchestrations = computed(() =>
  (orchestrationSummaryQuery.data.value ?? []).filter((o) => o.mode === 'global'),
);

const queryClient = useQueryClient();

const startInstanceMutation = useMutation({
  mutationFn: async (challengeId: number) => {
    const res = await api.post(`/instances/${challengeId}`);
    return res.data as {
      id: number;
      challenge_id: number;
      build_id: number;
      host: string;
      url: string;
    };
  },
  onSuccess: () => {
    queryClient.invalidateQueries({ queryKey: ['orchestration-summary'] });
  },
});

const stopInstanceMutation = useMutation({
  mutationFn: async (instanceId: number) => {
    await api.delete(`/instances/${instanceId}`);
  },
  onSuccess: () => {
    queryClient.invalidateQueries({ queryKey: ['orchestration-summary'] });
  },
});

const showDeleteDialog = ref(false);
const orchestrationToDelete = ref<OrchestrationSummary | null>(null);

const deleteOrchestrationMutation = useMutation({
  mutationFn: async (challengeId: number) => {
    await api.delete(`/orchestrations/${challengeId}`);
  },
  onSuccess: () => {
    showDeleteDialog.value = false;
    orchestrationToDelete.value = null;
    queryClient.invalidateQueries({ queryKey: ['orchestration-summary'] });
  },
});

const isStarting = computed(() => startInstanceMutation.isPending.value);
const isStopping = computed(() => stopInstanceMutation.isPending.value);
const isDeleting = computed(() => deleteOrchestrationMutation.isPending.value);

function canStart(orch: OrchestrationSummary) {
  if (isStarting.value || isStopping.value || isDeleting.value) return false;
  if (orch.global_instance_id) return false;
  if (orch.active_build_status !== 'success') return false;
  return true;
}

function canStop(orch: OrchestrationSummary) {
  if (isStopping.value || isDeleting.value) return false;
  if (!orch.global_instance_id) return false;
  return true;
}

function handleStart(orch: OrchestrationSummary) {
  if (!canStart(orch)) return;
  startInstanceMutation.mutate(orch.challenge_id);
}

function handleStop(orch: OrchestrationSummary) {
  if (!canStop(orch) || !orch.global_instance_id) return;
  stopInstanceMutation.mutate(orch.global_instance_id);
}

function openDeleteDialog(orch: OrchestrationSummary) {
  if (isDeleting.value) return;
  orchestrationToDelete.value = orch;
  showDeleteDialog.value = true;
}

function handleConfirmDelete() {
  if (!orchestrationToDelete.value || isDeleting.value) return;
  deleteOrchestrationMutation.mutate(orchestrationToDelete.value.challenge_id);
}

function handleCancelDelete() {
  if (isDeleting.value) return;
  showDeleteDialog.value = false;
  orchestrationToDelete.value = null;
}

function handleDialogOpenChange(open: boolean) {
  showDeleteDialog.value = open;
}

const isLoadingSummary = computed(() => orchestrationSummaryQuery.isLoading.value);
</script>

<template>
  <div class="flex flex-col gap-6">
    <div class="flex items-center justify-between gap-2">
      <div>
        <h1 class="text-xl leading-tight font-semibold">Orchestration</h1>
        <p class="text-muted-foreground text-sm">
          Upload de Dockerfile, builds et orchestration globale ou par personne.
        </p>
      </div>
      <div class="flex gap-2">
        <RouterLink to="/admin/orchestration/upload">
          <Button size="sm"> Uploader un Dockerfile </Button>
        </RouterLink>
      </div>
    </div>

    <div class="grid gap-4 md:grid-cols-3 lg:grid-cols-4">
      <Card>
        <CardHeader class="pb-2">
          <CardDescription>Orchestrations</CardDescription>
          <CardTitle class="text-2xl">
            {{ totalOrchestrations }}
          </CardTitle>
        </CardHeader>
      </Card>
      <Card>
        <CardHeader class="pb-2">
          <CardDescription>Builds</CardDescription>
          <CardTitle class="text-2xl">
            {{ totalBuilds }}
          </CardTitle>
        </CardHeader>
      </Card>
      <Card>
        <CardHeader class="pb-2">
          <CardDescription>Builds actifs</CardDescription>
          <CardTitle class="text-2xl">
            {{ activeSuccess }}
          </CardTitle>
        </CardHeader>
      </Card>
      <Card>
        <CardHeader class="pb-2">
          <CardDescription>Builds échoué / en attente</CardDescription>
          <CardTitle class="text-2xl">
            {{ activeFailed + activePending }}
          </CardTitle>
          <p class="text-muted-foreground mt-1 text-xs">
            Échecs: {{ activeFailed }} · Autres: {{ activePending }}
          </p>
        </CardHeader>
      </Card>
    </div>

    <Tabs default-value="builds" class="flex flex-col gap-4">
      <TabsList class="w-fit">
        <TabsTrigger value="builds"> Builds </TabsTrigger>
        <TabsTrigger value="instances"> Instances globales </TabsTrigger>
      </TabsList>

      <TabsContent value="instances" class="flex flex-col gap-4">
        <Card>
          <CardHeader>
            <CardTitle class="text-sm"> Instances globales </CardTitle>
            <CardDescription>
              Challenges en mode global, partageant une instance commune.
            </CardDescription>
          </CardHeader>
          <CardContent class="space-y-3">
            <div v-if="isLoadingSummary" class="text-muted-foreground text-xs">Chargement...</div>

            <div v-else-if="globalOrchestrations.length" class="space-y-2">
              <div
                v-for="orch in globalOrchestrations"
                :key="orch.id"
                class="flex items-start justify-between rounded-lg border px-3 py-3 text-sm"
              >
                <div class="space-y-1">
                  <p class="font-medium">
                    {{ orch.challenge_name }}
                  </p>
                  <p class="text-muted-foreground text-xs">
                    Orchestration #{{ orch.id }} · Builds : {{ orch.builds_count }}
                  </p>
                  <p class="text-muted-foreground text-xs">Mode : global</p>
                  <p class="text-muted-foreground text-xs">
                    Instance :
                    <a
                      v-if="orch.global_instance_host"
                      target="_blank"
                      rel="noopener noreferrer"
                      :href="`https://${orch.global_instance_host}/`"
                      class="font-medium underline"
                    >
                      {{ orch.global_instance_host }}
                    </a>
                    <span v-else> aucune instance en cours </span>
                  </p>
                </div>
                <div class="flex flex-col items-end gap-2">
                  <div class="flex items-center gap-2">
                    <Badge
                      v-if="orch.active_build_status"
                      variant="outline"
                      :class="
                        orch.active_build_status === 'success'
                          ? 'border-emerald-500 text-emerald-600'
                          : orch.active_build_status === 'failed'
                            ? 'border-destructive text-destructive'
                            : 'border-muted-foreground text-muted-foreground'
                      "
                    >
                      Build actif : {{ orch.active_build_status }}
                    </Badge>
                    <Badge
                      v-else
                      variant="outline"
                      class="border-muted-foreground text-muted-foreground"
                    >
                      Aucun build actif
                    </Badge>
                  </div>

                  <div class="flex items-center gap-2">
                    <Button size="sm" :disabled="!canStart(orch)" @click="handleStart(orch)">
                      <span v-if="isStarting"> Démarrage… </span>
                      <span v-else> Start </span>
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      :disabled="!canStop(orch)"
                      @click="handleStop(orch)"
                    >
                      <span v-if="isStopping"> Arrêt… </span>
                      <span v-else> Stop </span>
                    </Button>
                    <a
                      v-if="orch.global_instance_host"
                      :href="`https://${orch.global_instance_host}/`"
                      target="_blank"
                      rel="noreferrer"
                      class="text-primary text-xs underline"
                    >
                      Ouvrir
                    </a>
                  </div>
                </div>
              </div>
            </div>

            <p v-else class="text-muted-foreground text-xs">
              Aucun challenge en mode global pour le moment.
            </p>
          </CardContent>
        </Card>
      </TabsContent>

      <TabsContent value="builds" class="flex flex-col gap-4">
        <Card>
          <CardHeader>
            <CardTitle class="text-sm"> Builds </CardTitle>
            <CardDescription> Orchestrations et builds par challenge. </CardDescription>
          </CardHeader>
          <CardContent class="space-y-2">
            <div v-if="isLoadingSummary" class="text-muted-foreground text-xs">Chargement...</div>

            <div v-else-if="orchestrationSummaryQuery.data.value?.length" class="space-y-2">
              <div
                v-for="orch in orchestrationSummaryQuery.data.value"
                :key="orch.id"
                class="flex items-center justify-between rounded-lg border px-3 py-2 text-sm"
              >
                <div class="space-y-1">
                  <p class="font-medium">
                    {{ orch.challenge_name }}
                  </p>
                  <p class="text-muted-foreground text-xs">
                    Orchestration #{{ orch.id }} · Builds : {{ orch.builds_count }}
                  </p>
                  <p class="text-muted-foreground text-xs">
                    Mode :
                    <span v-if="orch.mode === 'global'"> global </span>
                    <span v-else> par personne </span>
                  </p>
                </div>
                <div class="flex items-center gap-2 text-right">
                  <Badge
                    v-if="orch.active_build_status"
                    variant="outline"
                    :class="
                      orch.active_build_status === 'success'
                        ? 'border-emerald-500 text-emerald-600'
                        : orch.active_build_status === 'failed'
                          ? 'border-destructive text-destructive'
                          : 'border-muted-foreground text-muted-foreground'
                    "
                  >
                    Build actif : {{ orch.active_build_status }}
                  </Badge>
                  <Badge
                    v-else
                    variant="outline"
                    class="border-muted-foreground text-muted-foreground"
                  >
                    Aucun build actif
                  </Badge>
                  <Button
                    size="sm"
                    variant="outline"
                    class="ml-2"
                    :disabled="isDeleting"
                    @click="openDeleteDialog(orch)"
                  >
                    Supprimer
                  </Button>
                </div>
              </div>
            </div>

            <p v-else class="text-muted-foreground text-xs">
              Aucune orchestration configurée pour le moment.
            </p>
          </CardContent>
        </Card>
      </TabsContent>
    </Tabs>

    <AlertDialog v-model:open="showDeleteDialog" @update:open="handleDialogOpenChange">
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle> Supprimer l’orchestration ? </AlertDialogTitle>
          <AlertDialogDescription>
            Êtes-vous sûr de vouloir supprimer l’orchestration du challenge «
            {{ orchestrationToDelete?.challenge_name }} » ? Toutes les instances et builds associés
            seront arrêtés et supprimés. Cette action est irréversible.
          </AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel :disabled="isDeleting" @click="handleCancelDelete">
            Annuler
          </AlertDialogCancel>
          <AlertDialogAction
            :disabled="isDeleting"
            class="bg-destructive hover:bg-destructive/90"
            @click="handleConfirmDelete"
          >
            <span v-if="isDeleting"> Suppression... </span>
            <span v-else> Supprimer </span>
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  </div>
</template>
