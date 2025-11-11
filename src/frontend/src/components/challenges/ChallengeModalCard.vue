<script setup lang="ts">
import { Challenge } from '@/components/challenges/composables/challenges';
import { toRefs, ref } from 'vue';
import api from '@/core/api';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import { useQueryClient } from '@tanstack/vue-query';
import { listChallenges } from '@/components/challenges/composables/challenges';

const props = defineProps<{ challenge: Challenge; editMode?: boolean }>();
const { challenge, editMode } = toRefs(props as any);

const dialog = useDialogStore();
const queryClient = useQueryClient();

const name = ref(challenge?.value?.name ?? '');
const description = ref(challenge?.value?.description ?? '');
const tags = ref((challenge?.value?.tags ?? []).join(', '));
const points = ref(challenge?.value?.points ?? 0);
const flag = ref(challenge?.value?.flag ?? '');
const visible = ref(challenge?.value?.visible ?? true);

const isEditing = ref(Boolean(editMode?.value ?? false));

async function save() {
  try {
    const payload: Record<string, unknown> = {};
    payload.name = name.value;
    payload.description = description.value;
    payload.tags = tags.value.split(',').map((t: string) => t.trim()).filter(Boolean);
    payload.points = Number(points.value);
    payload.flag = flag.value;
    payload.visible = Boolean(visible.value);

    const resp = await api.put(`/challenges/${challenge.value.id}`, payload, {
      headers: { 'X-Admin': 'true' },
    });

    // log server response (what the DB returned right after update)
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
</script>
<template>
  <div>
    <div class="flex items-center justify-between">
      <h2 class="font-barlow text-3xl font-bold">{{ name }}</h2>
      <div>
        <button
          v-if="!isEditing"
          @click="isEditing = true"
          class="rounded bg-gray-200 px-3 py-1"
        >
          Modifier
        </button>
      </div>
    </div>

    <div class="pt-3">
      <template v-if="isEditing">
        <div class="flex flex-col space-y-2">
          <label class="font-medium">Nom</label>
          <input v-model="name" class="rounded border p-2" />

          <label class="font-medium">Description</label>
          <textarea v-model="description" class="rounded border p-2" rows="4"></textarea>

          <label class="font-medium">Tags (séparés par des virgules)</label>
          <input v-model="tags" class="rounded border p-2" />

          <label class="font-medium">Points</label>
          <input type="number" v-model.number="points" class="rounded border p-2 w-32" />

          <label class="font-medium">Flag</label>
          <input v-model="flag" class="rounded border p-2" />

          <label class="inline-flex items-center">
            <input type="checkbox" v-model="visible" class="mr-2" /> Visible
          </label>

          <div class="pt-3">
            <button @click="save" class="mr-2 rounded bg-blue-500 px-3 py-1 text-white">Enregistrer</button>
            <button @click="cancel" class="rounded bg-gray-200 px-3 py-1">Annuler</button>
          </div>
        </div>
      </template>

      <template v-else>
        <div class="flex">
          <span v-for="tag in challenge.tags">{{ tag }}-</span>
        </div>
        <div class="text-md pt-3">{{ description }}</div>

        <!-- Submission form left as-is -->
        <form method="post" class="pt-3">
          <div class="flex items-end justify-between space-x-3">
            <div class="flex w-1/2 flex-col">
              <label for="submission">Entrez le flag</label>
              <input
                class="h-10 w-full rounded-md border-2 border-gray-200 focus:outline-blue-400"
                placeholder=""
                type=""
                name="submission"
                id="submission"
              />
            </div>
            <button
              class="h-10 w-1/2 cursor-not-allowed rounded-md border-2 bg-blue-400 font-medium text-white transition ease-in-out hover:border-blue-400 hover:bg-gray-100 hover:text-blue-400"
              type="button"
            >
              Verifier
            </button>
          </div>
        </form>
      </template>
    </div>
  </div>
</template>
