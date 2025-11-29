<script setup lang="ts">
import {
  AlertDialog,
  AlertDialogContent,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogCancel,
  AlertDialogAction,
} from '@/components/ui/alert-dialog';
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert';
import {
  useDeleteChallengeMutation,
  useSubmitFlagMutation,
  listChallenges,
} from '@/components/challenges/composables/challenges';
import type { Challenge } from '@/components/challenges/composables/challenges';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Checkbox } from '@/components/ui/checkbox';
import { toRefs, computed, ref, onMounted } from 'vue';
import { useMe } from '@/core/auth';
import { useCheckChallengeSolvedQuery } from '@/components/challenges/composables/challenges';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
  DialogDescription,
} from '@/components/ui/dialog';
import { Label } from '@/components/ui/label';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import api from '@/core/api';
import { AlertCircleIcon } from 'lucide-vue-next';
import { toast } from 'vue-sonner';

const props = defineProps<{ challenge: Challenge }>();
const { challenge } = toRefs(props);

const meQuery = useMe();
const isAdmin = computed(() => !!meQuery.data.value?.administrator);
const dialog = useDialogStore();

const hiddenGray = 'rgb(131 131 131 / 0.9)';

const solvedQuery = useCheckChallengeSolvedQuery(
  challenge,
  computed(() => !!meQuery.data.value),
);
const isSolved = computed(() => !!solvedQuery.data?.value?.is_valid);

const cardClass = computed(() => {
  if (isSolved.value) return 'bg-green-500/50 border border-green-800';
  return challenge.value.visible
    ? 'bg-blue-500/50 border border-blue-800 text-gray-950'
    : 'bg-gray-500/50 border border-gray-800';
});

const cardStyle = computed(() => {
  if (!challenge.value.visible && !isSolved.value) return { color: hiddenGray };
  return {};
});

const textColorClass = computed(() => {
  return isSolved.value || challenge.value.visible ? '' : 'text-gray-700';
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

const deleteMutation = useDeleteChallengeMutation();
const isDeleteDialogOpen = ref(false);

async function confirmDelete() {
  try {
    await deleteMutation.mutateAsync(challenge.value.id);
    const grouped = await listChallenges();
    queryClient.setQueryData(['challenges'], grouped);
    isDeleteDialogOpen.value = false;
    isOpen.value = false;
  } catch (err) {
    console.error('Failed to delete challenge', err);
  }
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
  if (!submissionStatus.value) {
    return false;
  }
  return submissionStatus.value.is_valid;
});

const canSubmit = computed(() => {
  const max = Number(maxSubmissions.value ?? 0);
  if (max === 0) return true;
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

/* EDIT FORM STATE (shadcn inputs) */

const name = ref(challenge.value.name ?? '');
const description = ref(challenge.value.description ?? '');
const tags = ref((challenge.value.tags ?? []).join(', '));
const points = ref(challenge.value.points ?? 0);
const flag = ref(challenge.value.flag ?? '');
const maxSubmissionsEdit = ref(challenge.value.max_submissions ?? 0);
const visible = ref(challenge.value.visible ?? true);

const selectedFile = ref<File | null>(null);
const uploadingFile = ref(false);

function onFileChange(event: Event) {
  const target = event.target as HTMLInputElement;
  const file = target.files?.[0] ?? null;
  selectedFile.value = file;
}

async function uploadChallengeFile(challengeId: number) {
  if (!selectedFile.value) return;

  const formData = new FormData();
  formData.append('files', selectedFile.value);

  try {
    uploadingFile.value = true;
    await api.post(`/challenges/${challengeId}/files`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    await fetchFiles();
    selectedFile.value = null;
  } catch (err) {
    console.error('Failed to upload challenge file', err);
  } finally {
    uploadingFile.value = false;
  }
}

async function deleteFile(fileId: number) {
  if (!window.confirm('Voulez-vous vraiment supprimer ce fichier ?')) return;

  try {
    await api.delete(`/challenges/files/${fileId}`);
    await fetchFiles();
  } catch (err) {
    console.error('Failed to delete challenge file', err);
  }
}

async function save() {
  try {
    const payload: Record<string, unknown> = {};
    payload.name = name.value;
    payload.description = description.value;
    payload.tags = tags.value
      .split(',')
      .map((t: string) => t.trim())
      .filter(Boolean);
    payload.points = Number(points.value);
    payload.flag = flag.value;
    payload.visible = Boolean(visible.value);
    payload.max_submissions = Number(maxSubmissionsEdit.value ?? 0);

    let resp;
    let challengeId: number;

    if (challenge.value.id) {
      resp = await api.put(`/challenges/${challenge.value.id}`, payload);
      challengeId = challenge.value.id as number;
    } else {
      resp = await api.post(`/challenges/`, payload);
      challengeId = resp.data.id;
      challenge.value.id = challengeId as any;
    }

    if (selectedFile.value) {
      await uploadChallengeFile(challengeId);
    }

    try {
      const grouped = await listChallenges();
      queryClient.setQueryData(['challenges'], grouped);
    } catch (err) {
      console.error('Failed to refresh challenges list after save', err);
    }

    isOpen.value = false;
    toast('Challenge enregistré', {
      description: 'Les modifications ont été sauvegardées.',
    });
  } catch (e) {
    console.error('Failed to save challenge', e);
  }
}

const isOpen = ref(false);

function cancel() {
  isOpen.value = false;
}

function formatPoints(points: number) {
  if (points > 0) {
    return `${points} points`;
  }
  return `${points} point`;
}
</script>

<template>
  <Dialog v-model:open="isOpen">
    <DialogContent>
      <DialogHeader>
        <Tabs default-value="challenge">
          <TabsList>
            <TabsTrigger value="challenge">Challenge</TabsTrigger>
            <TabsTrigger v-if="isAdmin" value="edit">Modifier</TabsTrigger>
            <TabsTrigger v-if="isAdmin" value="delete">Supprimer</TabsTrigger>
          </TabsList>

          <TabsContent value="delete">
            <div class="mt-4">
              <Alert variant="destructive">
                <AlertCircleIcon />
                <AlertTitle>Supprimer {{ challenge.name }} ?</AlertTitle>
                <AlertDescription>
                  <p>
                    Cette action est définitive. Une fois supprimé, ce challenge ne pourra plus être
                    récupéré.
                  </p>
                  <ul class="mt-2 list-inside list-disc space-y-1">
                    <li>Le challenge ne sera plus visible ni jouable</li>
                    <li>
                      Toutes les instances liées et l'orchestration vont être arrêtées et supprimées
                    </li>
                  </ul>
                </AlertDescription>
              </Alert>
              <Button
                @click="isDeleteDialogOpen = true"
                variant="destructive"
                type="button"
                class="mt-4 w-full"
              >
                Supprimer
              </Button>
            </div>
          </TabsContent>

          <TabsContent value="challenge">
            <DialogTitle class="mt-2 text-2xl font-bold">{{ challenge.name }}</DialogTitle>
            <div>{{ formatPoints(challenge.points) }}</div>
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
                    <span v-if="isStartingInstance">Démarrage...</span>
                    <span v-else>Start</span>
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    :disabled="!canStopInstance"
                    @click="handleStopInstance"
                  >
                    <span v-if="isStoppingInstance">Arrêt...</span>
                    <span v-else>Stop</span>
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
            </div>
            <Alert variant="destructive" :class="'mt-3 border-red-600'" v-if="!canSubmit">
              <AlertCircleIcon :class="'stroke-red-600'" />
              <AlertTitle class="text-red-600"> Nombre maximal de soumissions atteint. </AlertTitle>
            </Alert>

            <form :onSubmit="handleFlagUpdate" class="mt-4">
              <Label class="mb-2 font-medium" for="flag" v-if="!isValidFlag">Entrer un flag</Label>
              <div class="flex gap-2" v-if="!isValidFlag">
                <Input
                  type="text"
                  id="flag"
                  v-model="submissionFlag"
                  :disabled="!challenge.visible || !canSubmit"
                />
                <Button variant="default" class="px-8" :disabled="!challenge.visible || !canSubmit"
                  >Vérifier</Button
                >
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
              <AlertTitle :class="submissionSuccess ? 'text-green-600' : 'text-red-600'">
                {{ submissionMsg }}
              </AlertTitle>
            </Alert>
          </TabsContent>

          <TabsContent value="edit" v-if="isAdmin">
            <DialogTitle class="mt-2 text-2xl font-bold">Modifier le challenge</DialogTitle>

            <form class="mt-4 space-y-4" @submit.prevent="save">
              <div class="space-y-1">
                <Label class="mb-2" for="name">Nom</Label>
                <Input id="name" v-model="name" />
              </div>

              <div class="space-y-1">
                <Label class="mb-2" for="description">Description</Label>
                <Textarea id="description" v-model="description" rows="4" />
              </div>

              <div class="space-y-1">
                <Label class="mb-2" for="tags">Tags (séparés par des virgules)</Label>
                <Input id="tags" v-model="tags" />
              </div>

              <div class="space-y-1">
                <Label class="mb-2" for="points">Points</Label>
                <Input id="points" type="number" v-model.number="points" class="w-32" />
              </div>

              <div class="space-y-1">
                <Label class="mb-2" for="flag-edit">Flag</Label>
                <Input id="flag-edit" v-model="flag" />
              </div>

              <div class="space-y-1">
                <Label class="mb-2" for="max-sub"
                  >Nombre maximal de soumissions (0 pour illimité)</Label
                >
                <Input
                  id="max-sub"
                  type="number"
                  min="0"
                  v-model.number="maxSubmissionsEdit"
                  class="w-32"
                />
              </div>

              <div class="flex items-center space-x-2">
                <Checkbox id="visible" v-model:checked="visible" />
                <Label class="mb-1" for="visible">Visible</Label>
              </div>

              <div class="space-y-2 pt-2">
                <Label class="mb-1" for="file-input">Fichier du challenge</Label>
                <Input id="file-input" type="file" @change="onFileChange" />
                <div v-if="selectedFile" class="mt-1 text-sm text-gray-600">
                  Fichier sélectionné : {{ selectedFile.name }}
                </div>

                <div v-if="uploadingFile" class="mt-1 text-sm text-gray-500">
                  Téléversement en cours...
                </div>

                <div v-if="existingFiles.length" class="mt-3 text-sm">
                  <div class="font-medium">Fichiers existants</div>
                  <ul class="mt-1 space-y-1">
                    <li v-for="f in existingFiles" :key="f.id" class="flex items-center gap-2">
                      <a
                        :href="`/api/challenges/files/${f.id}`"
                        target="_blank"
                        class="text-blue-600 underline"
                      >
                        {{ f.original_name }}
                      </a>
                      <span class="text-xs text-gray-500">
                        {{ formatSize(f.size) }}
                      </span>
                      <Button
                        v-if="isAdmin"
                        type="button"
                        variant="ghost"
                        class="h-6 px-2 text-xs"
                        @click="deleteFile(f.id)"
                      >
                        Supprimer
                      </Button>
                    </li>
                  </ul>
                </div>
              </div>

              <div class="flex justify-between pt-4">
                <div class="ml-auto flex gap-2">
                  <Button type="button" variant="outline" @click="cancel">Annuler</Button>
                  <Button type="submit">Enregistrer</Button>
                </div>
              </div>
            </form>
          </TabsContent>
        </Tabs>
      </DialogHeader>
    </DialogContent>
  </Dialog>

  <AlertDialog v-model:open="isDeleteDialogOpen" class="max-w-2xl">
    <AlertDialogContent>
      <AlertDialogHeader>
        <AlertDialogTitle>Supprimer {{ challenge.name }}</AlertDialogTitle>
        <AlertDialogDescription>
          Cette action est irréversible. Voulez-vous supprimer {{ challenge.name }} ?
        </AlertDialogDescription>
      </AlertDialogHeader>
      <AlertDialogFooter>
        <AlertDialogCancel>Annuler</AlertDialogCancel>
        <AlertDialogAction
          @click="confirmDelete"
          class="bg-destructive hover:bg-destructive/90 focus-visible:ring-destructive/20 dark:focus-visible:ring-destructive/40 dark:bg-destructive/60 text-white shadow-xs"
        >
          Supprimer
        </AlertDialogAction>
      </AlertDialogFooter>
    </AlertDialogContent>
  </AlertDialog>

  <div
    role="button"
    tabindex="0"
    @click="isOpen = true"
    :class="[
      'mx-auto flex w-full max-w-sm cursor-pointer items-center justify-center rounded-2xl py-8',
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
          :class="[
            'rounded-md border px-3 py-0.5 text-sm font-medium',
            'max-w-20 truncate shadow-sm',
          ]"
          :style="tagInlineStyle"
          style="min-width: 40px; text-align: center"
        >
          {{ tag }}
        </span>
      </div>
    </div>
  </div>
</template>
