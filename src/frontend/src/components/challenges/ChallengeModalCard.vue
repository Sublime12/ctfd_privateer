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
const visible = ref(challenge?.value?.visible ?? true);

const isEditing = ref(Boolean(editMode?.value ?? false));
const notFound = ref(false);
const loading = ref(false);

const meQuery = useMe();
const isAdmin = computed(() => !!meQuery.data.value?.administrator);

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

    let resp;
    if (challenge?.value?.id) {
      resp = await api.put(`/challenges/${challenge.value.id}`, payload);
    } else {
      resp = await api.post(`/challenges/`, payload);
    }

    console.log('Saved challenge (server DB):', resp.data);

    try {
      const grouped = await listChallenges();
      queryClient.setQueryData(['challenges'], grouped);
      console.log('Refetched grouped challenges and updated cache:', grouped);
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
  console.log('sub status: ', submissionStatus.value);
  if (!submissionStatus.value) {
    return false;
  }
  return submissionStatus.value.is_valid;
});

async function handleFlagUpdate() {
  const submissionStatus = await submitFlag({
    flag: submissionFlag.value,
    challengeId: challenge.value.id,
  });
  await refetch();

  submissionSuccess.value = submissionStatus.is_valid;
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
</script>
<template>
  <div>
    <div class="flex items-center justify-between pr-5">
      <h2 class="font-barlow text-3xl font-bold">{{ name }}</h2>
      <div class="flex items-center gap-3">
        <button
          v-if="!isEditing && isAdmin"
          @click="isEditing = true"
          class="rounded bg-gray-200 px-3 py-1"
        >
          Modifier
        </button>
        <button
          v-if="!isEditing && isAdmin"
          @click.stop="openDelete"
          class="rounded bg-red-600 px-3 py-1 text-white"
        >
          Supprimer
        </button>
      </div>
    </div>

    <div class="pt-3">
      <template v-if="loadingSubmission">
        <div>Loading challenge...</div>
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

          <label class="inline-flex items-center">
            <input type="checkbox" v-model="visible" class="mr-2" /> Visible
          </label>

          <div class="pt-3">
            <button @click="save" class="mr-2 rounded bg-blue-500 px-3 py-1 text-white">
              Enregistrer
            </button>
            <button @click="cancel" class="rounded bg-gray-200 px-3 py-1">Annuler</button>
          </div>
        </div>
      </template>

      <template v-else>
        <div class="mt-2 flex flex-row items-center gap-2">
          <span
            v-for="tag in challenge.tags"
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

        <!-- Submission form left as-is -->
        <form method="post" class="pt-3">
          <div v-if="loading">loading last flag submission</div>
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
              <label for="submission">Entrez le flag</label>
              <input
                class="h-10 w-full rounded-md border-2 border-gray-200 focus:outline-blue-400"
                placeholder=""
                type=""
                name="submission"
                id="submission"
                v-model="submissionFlag"
              />
            </div>
            <button
              class="h-10 w-1/2 cursor-pointer rounded-md border-2 bg-blue-400 font-medium text-white transition ease-in-out hover:border-blue-400 hover:bg-gray-100 hover:text-blue-400"
              type="button"
              @click="handleFlagUpdate"
            >
              Verifier
            </button>
          </div>
          <div
            v-else
            class="font-barlow rounded bg-green-700 py-2 text-center font-semibold text-white"
          >
            The challenge has been validated
          </div>
        </form>
      </template>
    </div>
  </div>
</template>
