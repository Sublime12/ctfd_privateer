<script setup lang="ts">
import ChallengeModalCard from '@/components/challenges/ChallengeModalCard.vue';
import ConfirmDialog from '@/components/dialogs/ConfirmDialog.vue';
import { Alert } from '@/components/ui/alert';
import {
  useDeleteChallengeMutation,
  useSubmitFlagMutation,
} from '@/components/challenges/composables/challenges';
import type { Challenge } from '@/components/challenges/composables/challenges';
import { Input } from '@/components/ui/input';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import { toRefs, computed, ref, onMounted } from 'vue';
import { useMe } from '@/core/auth';
import { useCheckChallengeSolvedQuery } from '@/components/challenges/composables/challenges';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import { Label } from '@/components/ui/label';

import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query';
import api from '@/core/api';
import { AlertCircleIcon } from 'lucide-vue-next';

const props = defineProps<{ challenge: Challenge }>();
const { challenge } = toRefs(props);

const dialog = useDialogStore();
const meQuery = useMe();
const isAdmin = computed(() => !!meQuery.data.value?.administrator);

const hiddenGray = 'rgb(131 131 131 / 0.9)';

const solvedQuery = useCheckChallengeSolvedQuery(
  challenge,
  computed(() => !!meQuery.data.value),
);
const isSolved = computed(() => !!solvedQuery.data?.value?.is_valid);

const cardClass = computed(() => {
  if (isSolved.value) return 'bg-green-600 text-white';
  return challenge.value.visible ? 'bg-[#2E78A7] text-white' : 'bg-gray-300';
});

const cardStyle = computed(() => {
  if (!challenge.value.visible && !isSolved.value) return { color: hiddenGray };
  return {};
});

const textColorClass = computed(() => {
  return isSolved.value || challenge.value.visible ? 'text-white' : 'text-gray-700';
});

const tagInlineStyle = computed(() => {
  if (isSolved.value || challenge.value.visible) {
    return {
      borderColor: 'rgb(59 130 246 / 1)',
      color: 'rgb(29 78 216 / 1)',
      backgroundColor: 'rgb(239 246 255 / 1)',
    };
  }
  return { borderColor: hiddenGray, color: hiddenGray, backgroundColor: 'transparent' };
});

function openModal() {
  dialog.show(ChallengeModalCard, { challenge: challenge });
}

function openEditModal() {
  dialog.show(ChallengeModalCard, { challenge: challenge, editMode: true });
}

const deleteMutation = useDeleteChallengeMutation();

function openDelete() {
  dialog.show(ConfirmDialog, {
    message: `Êtes-vous sûrs que vous voulez supprimer le challenge ${challenge.value.name}?`,
    confirmText: 'Supprimer',
    cancelText: 'Annuler',
    onConfirm: async () => {
      try {
        await deleteMutation.mutateAsync(challenge.value.id);
      } catch (err) {
        console.error('Failed to delete challenge', err);
      }
    },
  });
}

const orchestrationSummaryQuery = useQuery({
  queryKey: ['orchestration-summary'],
  queryFn: async () => {
    const res = await api.get<any[]>('/orchestrations/summary');
    return res.data;
  },
});

const queryClient = useQueryClient();

const orchestrationForChallenge = computed(() => {
  return (
    orchestrationSummaryQuery.data.value?.find((o) => o.challenge_id === challenge.value.id) ?? null
  );
});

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

const isLoadingOrchestration = computed(() => orchestrationSummaryQuery.isLoading.value);
const isStartingInstance = computed(() => startInstanceMutation.isPending.value);
const isStoppingInstance = computed(() => stopInstanceMutation.isPending.value);

const instanceHost = computed(() => orchestrationForChallenge.value?.global_instance_host ?? null);
const hasInstance = computed(() => !!orchestrationForChallenge.value?.global_instance_id);

const canStartInstance = computed(() => {
  const orch = orchestrationForChallenge.value;
  if (!orch) return false;
  if (isStartingInstance.value || isStoppingInstance.value) return false;
  if (orch.global_instance_id) return false;
  if (orch.active_build_status !== 'success') return false;
  return true;
});

const canStopInstance = computed(() => {
  const orch = orchestrationForChallenge.value;
  if (!orch) return false;
  if (isStoppingInstance.value) return false;
  if (!orch.global_instance_id) return false;
  return true;
});

function handleStartInstance() {
  const orch = orchestrationForChallenge.value;
  if (!orch || !canStartInstance.value) return;
  startInstanceMutation.mutate(orch.challenge_id);
}

function handleStopInstance() {
  const orch = orchestrationForChallenge.value;
  if (!orch || !orch.global_instance_id || !canStopInstance.value) return;
  stopInstanceMutation.mutate(orch.global_instance_id);
}

type ChallengeFile = {
  id: number;
  original_name: string;
  size: number | null;
  content_type: string | null;
  created_at: string;
};

const existingFiles = ref<ChallengeFile[]>([]);
const loadingFiles = ref(false);

function formatSize(size: number | null): string {
  if (!size || size <= 0) return '';
  if (size < 1024) return `${size} o`;
  const kb = size / 1024;
  if (kb < 1024) return `${kb.toFixed(1)} Ko`;
  const mb = kb / 1024;
  return `${mb.toFixed(1)} Mo`;
}

async function fetchFiles() {
  if (!challenge.value.id) return;
  try {
    loadingFiles.value = true;
    const { data } = await api.get<ChallengeFile[]>(`/challenges/${challenge.value.id}/files`);
    existingFiles.value = data;
  } catch (err) {
    console.error('Failed to fetch challenge files', err);
  } finally {
    loadingFiles.value = false;
  }
}

const submissionFlag = ref('');
const { mutateAsync: submitFlag } = useSubmitFlagMutation();

const submissionSuccess = ref(false);
const showSubmissionResult = ref(false);

const submissionMsg = computed(() => {
  if (submissionSuccess.value) {
    return 'Le flag est correct';
  } else {
    return 'Le flag est incorrect';
  }
});

const {
  data: submissionStatus,
  refetch,
  isLoading: loading,
} = useCheckChallengeSolvedQuery(challenge);

const triesUsed = computed(() => submissionStatus.value?.tries_used ?? 0);
const maxSubmissions = computed(() => {
  return submissionStatus.value?.max_submissions ?? challenge.value?.max_submissions ?? 0;
});

const isValidFlag = computed(() => {
  console.log('sub status: ', submissionStatus.value);
  if (!submissionStatus.value) {
    return false;
  }
  return submissionStatus.value.is_valid;
});

const canSubmit = computed(() => {
  const max = Number(maxSubmissions.value ?? 0);
  if (max === 0) return true; // 0 means unlimited
  return Number(triesUsed.value ?? 0) < max;
});

async function handleFlagUpdate(e: Event) {
  e.preventDefault();
  if (!canSubmit.value) {
    showSubmissionResult.value = true;
    submissionSuccess.value = false;
    setTimeout(() => {
      showSubmissionResult.value = false;
    }, 5000);
    return;
  }

  const submissionStatusResult = await submitFlag({
    flag: submissionFlag.value,
    challengeId: challenge.value.id as number,
  });
  await refetch();

  submissionSuccess.value = submissionStatusResult.is_valid;
  showSubmissionResult.value = true;

  setTimeout(() => {
    showSubmissionResult.value = false;
  }, 2000);
}

onMounted(() => {
  if (challenge.value.id) {
    fetchFiles();
  }
});
</script>

<template>
  <Dialog>
    <DialogTrigger>Open</DialogTrigger>
    <DialogContent>
      <DialogHeader>
        <Tabs default-value="challenge">
          <TabsList>
            <TabsTrigger value="challenge"> Challenge </TabsTrigger>
          </TabsList>
          <TabsContent value="challenge">
            <DialogTitle class="mt-2 text-2xl font-bold"> {{ challenge.name }} </DialogTitle>
            <div class="mt-2 mb-4">
              <span
                v-for="tag in challenge.tags ?? []"
                :key="tag"
                :class="['my-4 mr-2 rounded-md border px-3 py-0.5 text-sm font-medium shadow-sm']"
                :style="
                  challenge.visible
                    ? {
                        borderColor: 'rgb(59 130 246 / 1)',
                        color: 'rgb(29 78 216 / 1)',
                        backgroundColor: 'rgb(239 246 255 / 1)',
                      }
                    : { borderColor: hiddenGray, color: hiddenGray, backgroundColor: 'transparent' }
                "
                style="min-width: 40px; text-align: center"
              >
                {{ tag }}
              </span>
            </div>

            <DialogDescription>
              {{ challenge.description }}
            </DialogDescription>

            <div v-if="isLoadingOrchestration" class="text-muted-foreground text-xs">
              Chargement de l'instance...
            </div>

            <div
              v-else-if="orchestrationForChallenge"
              class="my-3 flex items-start justify-between gap-4 rounded-lg border px-3 py-3 text-sm"
            >
              <div class="space-y-2">
                <p class="text-muted-foreground text-xs">
                  No. du build :
                  {{ orchestrationForChallenge.builds_count }}
                </p>

                <p class="text-muted-foreground text-xs">
                  Instance :
                  <a
                    v-if="instanceHost"
                    :href="`https://${instanceHost}/`"
                    target="_blank"
                    rel="noreferrer"
                    class="font-medium underline"
                  >
                    {{ instanceHost }}
                  </a>
                  <span v-else> aucune instance en cours </span>
                </p>
              </div>

              <div class="flex flex-col items-end gap-2">
                <div
                  class="flex items-center gap-2"
                  v-show="orchestrationForChallenge.mode == 'per_user'"
                >
                  <Button size="sm" :disabled="!canStartInstance" @click="handleStartInstance">
                    <span v-if="isStartingInstance"> Démarrage... </span>
                    <span v-else> Start </span>
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    :disabled="!canStopInstance"
                    @click="handleStopInstance"
                  >
                    <span v-if="isStoppingInstance"> Arrêt... </span>
                    <span v-else> Stop </span>
                  </Button>
                </div>

                <a
                  v-if="hasInstance && instanceHost"
                  :href="`https://${instanceHost}/`"
                  target="_blank"
                  rel="noreferrer"
                  class="text-primary text-xs underline"
                >
                  Ouvrir l'instance
                </a>
              </div>
            </div>

            <div v-if="existingFiles.length" class="mt-4 text-sm">
              <div class="mb-1 font-medium">Fichiers du challenge</div>
              <ul class="list-inside list-disc">
                <li v-for="f in existingFiles" :key="f.id">
                  <a
                    :href="`/api/challenges/files/${f.id}`"
                    target="_blank"
                    class="text-blue-600 underline"
                  >
                    {{ f.original_name }}
                  </a>
                  <span class="ml-1 text-xs text-gray-500">
                    {{ formatSize(f.size) }}
                  </span>
                </li>
              </ul>
            </div>

            <div class="mt-4 flex w-1/2 flex-col" v-if="!isValidFlag">
              <div class="mb-1 text-sm text-gray-900">
                Tentatives: {{ triesUsed }} / {{ maxSubmissions === 0 ? '∞' : maxSubmissions }}
              </div>
              <div v-if="!canSubmit" class="mb-1 text-sm text-red-600">
                Nombre maximal de soumissions atteint.
              </div>
            </div>

            <form :onSubmit="handleFlagUpdate" class="mt-4">
              <Label class="mb-2 font-medium" for="flag" v-if="!isValidFlag">Entrer un flag</Label>
              <div class="flex gap-2" v-if="!isValidFlag">
                <Input type="text" id="flag" v-model="submissionFlag" />
                <Button variant="secondary">Vérifier</Button>
              </div>
              <Alert variant="default" class="border-green-600" v-else>
                <AlertCircleIcon class="stroke-green-600" />
                <AlertTitle class="text-green-600">Le flag a été validé!</AlertTitle>
              </Alert>
            </form>
            <div v-if="loading">chargement de la dernière soumission de flag...</div>
            <Alert
              variant="default"
              :class="submissionSuccess ? 'mt-3 border-green-600' : 'mt-3 border-red-600'"
              v-else-if="showSubmissionResult"
            >
              <AlertCircleIcon :class="submissionSuccess ? 'stroke-green-600' : 'stroke-red-600'" />
              <AlertTitle :class="submissionSuccess ? 'text-green-600' : 'text-red-600'">{{
                submissionMsg
              }}</AlertTitle>
            </Alert>
            <div
              :class="[
                submissionSuccess
                  ? 'font-seminbold rounded bg-green-500 text-white'
                  : 'font-seminbold rounded bg-red-700 text-white',
              ]"
              v-else-if="showSubmissionResult"
            >
              {{ submissionMsg }}
            </div>
          </TabsContent>
        </Tabs>
      </DialogHeader>
    </DialogContent>
  </Dialog>

  <div
    @click="openModal()"
    role="button"
    tabindex="0"
    @keydown.enter="openModal()"
    :class="[
      'm-4 flex h-60 w-[400px] cursor-pointer items-center justify-center rounded-2xl',
      cardClass,
    ]"
    :style="cardStyle"
  >
    <div class="flex flex-col items-center">
      <span :class="['font-barlow text-2xl font-bold', textColorClass]">
        {{ challenge.name }}
      </span>
      <span :class="textColorClass">{{ challenge.points }} points</span>

      <div class="mt-3 flex flex-row items-center gap-2">
        <span
          v-for="tag in challenge.tags"
          :key="tag"
          :class="['rounded-md border px-3 py-0.5 text-sm font-medium', 'shadow-sm']"
          :style="tagInlineStyle"
          style="min-width: 40px; text-align: center"
        >
          {{ tag }}
        </span>
      </div>
      <div v-if="isAdmin" class="mt-4 mb-4 w-full">
        <div
          class="w-full border-t"
          :class="challenge.visible ? 'border-white/30' : 'border-gray-300'"
        />
      </div>
      <div class="flex items-center gap-3">
        <button
          v-if="isAdmin"
          @click.stop="openEditModal()"
          class="cursor-pointer rounded-md bg-white/90 px-3 py-1 text-sm font-medium text-black hover:bg-white"
          type="button"
        >
          Modifier
        </button>
        <button
          v-if="isAdmin"
          @click.stop="openDelete()"
          class="cursor-pointer rounded-md bg-red-600 px-3 py-1 text-sm font-medium text-white hover:bg-red-500"
          type="button"
        >
          Supprimer
        </button>
      </div>
    </div>
  </div>
</template>
