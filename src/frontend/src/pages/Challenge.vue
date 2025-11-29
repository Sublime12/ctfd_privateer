<script setup lang="ts">
import { computed } from 'vue';
import ChallengeCard from '@/components/challenges/ChallengeCard.vue';
import { useListChallengesQuery } from '@/components/challenges/composables/challenges';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import ChallengeModalCard from '@/components/challenges/ChallengeModalCard.vue';
import { useMe } from '@/core/auth';

const dialog = useDialogStore();

function openCreate() {
  dialog.show(
    ChallengeModalCard,
    {
      challenge: {
        name: '',
        description: '',
        tags: [],
        points: 0,
        flag: '',
        visible: true,
      },
      editMode: true,
    },
    { dialogType: 'challenge' },
  );
}
const { data: challenges, isLoading, isError } = useListChallengesQuery();

const groupedChallenges = computed(() => challenges?.value ?? {});
const hasChallenges = computed(() => Object.keys(groupedChallenges.value).length > 0);
const meQuery = useMe();
const isAdmin = computed(() => !!meQuery.data.value?.administrator);
</script>

<template>
  <div class="bg-zinc-100 py-24 text-center text-4xl font-bold">
    <h1>Challenges</h1>
  </div>

  <div class="mb-32 flex flex-col flex-wrap items-center justify-center space-y-8 space-x-2 py-4">
    <div class="flex w-full justify-end pr-8">
      <div v-if="isAdmin">
        <button @click="openCreate" class="rounded bg-blue-600 px-4 py-2 text-white">
          Créer un challenge
        </button>
      </div>
    </div>
    <div v-if="isLoading">Loading challenges...</div>

    <div v-else-if="isError">Erreur lors du chargement des challenges.</div>

    <div v-else-if="hasChallenges" v-for="tag in Object.keys(challenges || {})" class="">
      <h4 class="my-4 text-2xl font-bold md:text-3xl">
        {{ tag }}
      </h4>

      <div class="grid grid-cols-1 gap-6 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4">
        <ChallengeCard
          v-for="challenge in challenges?.[tag] || []"
          :key="challenge.id"
          :challenge="challenge"
        />
      </div>
    </div>
    <div v-else>Aucun challenge pour le moment.</div>
  </div>
</template>
