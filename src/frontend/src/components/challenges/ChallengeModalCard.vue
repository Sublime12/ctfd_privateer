<script setup lang="ts">
import { Challenge } from '@/components/challenges/composables/challenges';
import { toRefs, ref, onMounted, computed } from 'vue';
import { useMe } from '@/core/auth';
import api from '@/core/api';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import { useQueryClient } from '@tanstack/vue-query';
import ConfirmDialog from '@/components/dialogs/ConfirmDialog.vue';
import { useDeleteChallengeMutation } from '@/components/challenges/composables/challenges';
import { listChallenges } from '@/components/challenges/composables/challenges';
import {
  useCheckChallengeSolvedQuery,
  useSubmitFlagMutation,
} from '@/components/challenges/composables/challenges';

const props = defineProps<{ challenge: Partial<Challenge>; editMode?: boolean }>();
const { challenge, editMode } = toRefs(props as any);

const dialog = useDialogStore();
const queryClient = useQueryClient();
const deleteMutation = useDeleteChallengeMutation();

function openDelete() {
  dialog.show(ConfirmDialog, {
    message: `Êtes-vous sûrs que vous voulez supprimer le challenge ${challenge.value.name}?`,
    confirmText: 'Supprimer',
    cancelText: 'Annuler',
    onConfirm: async () => {
      try {
        await deleteMutation.mutateAsync(challenge.value.id as number);
      } catch (err) {
        console.error('Failed to delete challenge', err);
      }
    },
  });
}

const name = ref(challenge?.value?.name ?? '');
const description = ref(challenge?.value?.description ?? '');
const tags = ref((challenge?.value?.tags ?? []).join(', '));
const points = ref(challenge?.value?.points ?? 0);
const flag = ref(challenge?.value?.flag ?? '');
const maxSubmissionsEdit = ref(challenge?.value?.max_submissions ?? 0);
const visible = ref(challenge?.value?.visible ?? true);

const isEditing = ref(Boolean(editMode?.value ?? false));
const notFound = ref(false);
const loading = ref(false);

const { isAdmin } = useMe();

type ChallengeFile = {
  id: number;
  original_name: string;
  size: number | null;
  content_type: string | null;
  created_at: string;
};

const existingFiles = ref<ChallengeFile[]>([]);
const selectedFile = ref<File | null>(null);
const uploadingFile = ref(false);

function onFileChange(event: Event) {
  const target = event.target as HTMLInputElement;
  const file = target.files?.[0] ?? null;
  selectedFile.value = file;
}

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
    const { data } = await api.get(`/challenges/${challenge.value.id}/files`);
    existingFiles.value = data;
  } catch (err) {
    console.error('Failed to fetch challenge files', err);
  }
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
    // refresh liste des fichiers
    await fetchFiles();

    selectedFile.value = null;
  } catch (err) {
    console.error('Failed to upload challenge file', err);
  } finally {
    uploadingFile.value = false;
  }
}

<<<<<<< HEAD
async function deleteFile(fileId: number) {
  if (!window.confirm('Voulez-vous vraiment supprimer ce fichier ?')) return;

  try {
    await api.delete(`/challenges/files/${fileId}`);
    await fetchFiles(); // recharger la liste après suppression
  } catch (err) {
    console.error('Failed to delete challenge file', err);
=======
type ChallengeFile = {
  id: number;
  original_name: string;
  size: number | null;
  content_type: string | null;
  created_at: string;
};

const existingFiles = ref<ChallengeFile[]>([]);
const selectedFile = ref<File | null>(null);
const uploadingFile = ref(false);

function onFileChange(event: Event) {
  const target = event.target as HTMLInputElement;
  const file = target.files?.[0] ?? null;
  selectedFile.value = file;
}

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
    const { data } = await api.get(`/challenges/${challenge.value.id}/files`);
    existingFiles.value = data;
  } catch (err) {
    console.error('Failed to fetch challenge files', err);
  }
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
    // refresh liste des fichiers
    await fetchFiles();

    selectedFile.value = null;
  } catch (err) {
    console.error('Failed to upload challenge file', err);
  } finally {
    uploadingFile.value = false;
>>>>>>> 2d35aea (feat(upload): add full challenge file upload support via API)
  }
}

onMounted(async () => {
  if (challenge?.value?.id && !isEditing.value) {
    loading.value = true;
    try {
      const resp = await api.get(`/challenges/${challenge.value.id}`);
      const server = resp.data;
      name.value = server.name ?? name.value;
      description.value = server.description ?? description.value;
      tags.value = (server.tags ?? []).join(', ');
      points.value = server.points ?? points.value;
      flag.value = server.flag ?? flag.value;
      visible.value = server.visible ?? visible.value;
      maxSubmissionsEdit.value = server.max_submissions ?? maxSubmissionsEdit.value;
    } catch (err: any) {
      if (err?.response?.status === 404) {
        notFound.value = true;
      } else {
        console.error('Failed to fetch challenge details', err);
      }
    } finally {
      loading.value = false;
    }
  }

  // charger les fichiers si on a déjà un id
  if (challenge?.value?.id) {
    await fetchFiles();
  }
});

const hiddenGray = 'rgb(131 131 131 / 0.9)';

function escapeHtml(unsafe: string) {
  return unsafe
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function linkifyText(text: string) {
  if (!text) return '';
  const escaped = escapeHtml(text);
  const urlRegex = /(https?:\/\/[^\s]+)|(www\.[^\s]+)/gi;
  return escaped.replace(urlRegex, (match) => {
    let href = match;
    if (!/^https?:\/\//i.test(href)) href = `https://${href}`;
    return `<a href="${href}" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline">${match}</a>`;
  });
}

const linkedDescription = computed(() => linkifyText(description.value));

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

    if (challenge?.value?.id) {
      resp = await api.put(`/challenges/${challenge.value.id}`, payload);
      challengeId = challenge.value.id as number;
    } else {
      resp = await api.post(`/challenges/`, payload);
      challengeId = resp.data.id;
      challenge.value.id = challengeId as any;
    }

    // Avoid logging potentially sensitive fields (like flags) from the server response.
    console.log('Saved challenge (id):', resp.data?.id, 'name:', resp.data?.name);

    if (selectedFile.value) {
      await uploadChallengeFile(challengeId);
    }

    try {
      const grouped = await listChallenges();
      queryClient.setQueryData(['challenges'], grouped);
      // Log only non-sensitive metadata to avoid leaking data to the browser console.
      console.log(
        'Refetched grouped challenges and updated cache: groups=',
        Object.keys(grouped).length,
      );
    } catch (err) {
      console.error('Failed to refresh challenges list after save', err);
    }

    dialog.close();
  } catch (e) {
    console.error('Failed to save challenge', e);
  }
}

function cancel() {
  dialog.close();
}

const submissionFlag = ref('');
const { mutateAsync: submitFlag } = useSubmitFlagMutation();

const { data: submissionStatus, refetch, isFetching } = useCheckChallengeSolvedQuery(challenge);
const isValidFlag = computed(() => {
  // Don't print submissionStatus to console — it may contain sensitive info.
  if (!submissionStatus.value) {
    return false;
  }
  return submissionStatus.value.is_valid;
});

async function handleFlagUpdate() {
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

const loadingSubmission = computed(() => isFetching && !showSubmissionResult);

const submissionSuccess = ref(false);
const showSubmissionResult = ref(false);

const submissionMsg = computed(() => {
  if (submissionSuccess.value) {
    return 'The flag is correct';
  } else {
    return 'The flag is incorrect';
  }
});

const triesUsed = computed(() => submissionStatus.value?.tries_used ?? 0);
const maxSubmissions = computed(() => {
  return submissionStatus.value?.max_submissions ?? challenge.value?.max_submissions ?? 0;
});
const canSubmit = computed(() => {
  const max = Number(maxSubmissions.value ?? 0);
  if (max === 0) return true; // 0 means unlimited
  return Number(triesUsed.value ?? 0) < max;
});
</script>

<template>
  <div>
    <div class="flex items-center justify-between pr-5">
      <h2 class="font-barlow text-3xl font-bold">{{ name }}</h2>
      <div class="flex items-center gap-3">
        <button
          v-if="!isEditing && isAdmin"
          @click="isEditing = true"
          class="cursor-pointer rounded bg-gray-200 px-3 py-1 hover:bg-gray-100"
        >
          Modifier
        </button>
        <button
          v-if="!isEditing && isAdmin"
          @click.stop="openDelete"
          class="cursor-pointer rounded bg-red-600 px-3 py-1 text-white hover:bg-red-500"
        >
          Supprimer
        </button>
      </div>
    </div>

    <div class="pt-3">
      <template v-if="loading">
        <div>Chargement des challenges...</div>
      </template>

      <template v-else-if="notFound">
        <div class="text-red-600">Ce challenge n'est plus disponible.</div>
        <div class="pt-3">
          <button @click="cancel" class="rounded bg-gray-200 px-3 py-1">Fermer</button>
        </div>
      </template>

      <template v-else-if="isEditing">
        <div class="flex flex-col space-y-2">
          <label class="font-medium">Nom</label>
          <input v-model="name" class="rounded border p-2" />

          <label class="font-medium">Description</label>
          <textarea v-model="description" class="rounded border p-2" rows="4"></textarea>

          <label class="font-medium">Tags (séparés par des virgules)</label>
          <input v-model="tags" class="rounded border p-2" />

          <label class="font-medium">Points</label>
          <input type="number" v-model.number="points" class="w-32 rounded border p-2" />

          <label class="font-medium">Flag</label>
          <input v-model="flag" class="rounded border p-2" />

          <label class="font-medium">Nombre maximal de soumissions (0 pour illimité)</label>
          <input
            type="number"
            v-model.number="maxSubmissionsEdit"
            min="0"
            class="w-32 rounded border p-2"
          />

          <label class="inline-flex items-center">
            <input type="checkbox" v-model="visible" class="mr-2" /> Visible
          </label>

          <div class="pt-2">
            <label class="font-medium">Fichier du challenge : </label>
            <input
              type="file"
              @change="onFileChange"
              class="mt-1 ml-4 cursor-pointer rounded border p-2"
            />
            <div v-if="selectedFile" class="mt-1 text-sm text-gray-600">
              Fichier sélectionné : {{ selectedFile.name }}
            </div>

            <div v-if="uploadingFile" class="mt-1 text-sm text-gray-500">
              Téléversement en cours...
            </div>

            <div v-if="existingFiles.length" class="mt-3 text-sm">
              <div class="font-medium">Fichiers existants</div>
              <ul class="list-inside list-disc">
                <li v-for="f in existingFiles" :key="f.id">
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

                  <button
                    v-if="isAdmin"
                    type="button"
                    @click="deleteFile(f.id)"
                    class="ml-2 cursor-pointer rounded bg-red-600 px-2 py-0.5 text-xs text-white hover:bg-red-500"
                  >
                    Supprimer
                  </button>
                </li>
              </ul>
            </div>
          </div>

          <div class="pt-3">
            <button
              @click="save"
              class="mr-2 cursor-pointer rounded bg-blue-500 px-3 py-1 text-white hover:bg-blue-600"
            >
              Enregistrer
            </button>
            <button
              @click="cancel"
              class="cursor-pointer rounded bg-gray-200 px-3 py-1 hover:bg-gray-400"
            >
              Annuler
            </button>
          </div>
        </div>
      </template>

      <template v-else>
        <div class="mt-2 flex flex-row items-center gap-2">
          <span
            v-for="tag in challenge.tags ?? []"
            :key="tag"
            :class="['rounded-md border px-3 py-0.5 text-sm font-medium shadow-sm']"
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
        <div class="text-md pt-3" v-html="linkedDescription"></div>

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

        <form method="post" class="pt-3">
          <div v-if="loading">chargement de la dernière soumission de flag...</div>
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
          <div class="flex items-end justify-between space-x-3" v-else-if="!isValidFlag">
            <div class="flex w-1/2 flex-col">
              <div class="mb-1 text-sm text-gray-900">
                Tentatives: {{ triesUsed }} / {{ maxSubmissions === 0 ? '∞' : maxSubmissions }}
              </div>
              <div v-if="!canSubmit" class="mb-1 text-sm text-red-600">
                Nombre maximal de soumissions atteint.
              </div>
              <label for="submission">Entrez le flag</label>
              <input
                class="h-10 w-full rounded-md border-2 border-gray-200 focus:outline-blue-400"
                placeholder=""
                type=""
                name="submission"
                id="submission"
                v-model="submissionFlag"
                :disabled="!canSubmit"
                :class="!canSubmit ? 'cursor-not-allowed opacity-50' : ''"
              />
            </div>
            <button
              :disabled="!canSubmit"
              :class="[
                'h-10 w-1/2 rounded-md border-2 font-medium text-white transition ease-in-out',
                canSubmit
                  ? 'cursor-pointer bg-blue-400 text-white hover:border-blue-400 hover:bg-gray-100 hover:text-blue-400'
                  : 'cursor-not-allowed bg-gray-300 text-gray-600 opacity-50',
              ]"
              type="button"
              @click="handleFlagUpdate"
            >
              Vérifier
            </button>
          </div>
          <div
            v-else
            class="font-barlow rounded bg-green-700 py-2 text-center font-semibold text-white"
          >
            Ce challenge a été validé !
          </div>
        </form>
      </template>
    </div>
  </div>
</template>
