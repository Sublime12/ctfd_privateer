<script setup lang="ts">
import { computed } from 'vue';
import ChallengeCard from '@/components/challenges/ChallengeCard.vue';
import { useListChallengesQuery } from '@/components/challenges/composables/challenges';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import ChallengeModalCard from '@/components/challenges/ChallengeModalCard.vue';
import { useMe } from '@/core/auth';

const dialog = useDialogStore();

function openCreate() {
  dialog.show(ChallengeModalCard, {
    challenge: {
      name: '',
      description: '',
      tags: [],
      points: 0,
      flag: '',
      visible: true,
    },
    editMode: true,
  });
}
const { data: challenges, isFetching } = useListChallengesQuery();
const meQuery = useMe();
const isAdmin = computed(() => !!meQuery.data.value?.administrator);
</script>

<template>
  <div
    class="flex h-[720px] items-center justify-center bg-gray-200 bg-[url(../assets/img/challenge_header.png)] bg-contain bg-center"
  >
    <div class="font-barlow text-6xl font-bold text-white">CHALLENGES</div>
  </div>

  <div class="flex flex-col flex-wrap items-center justify-center space-y-2 space-x-2 py-4">
    <div class="flex w-full justify-end pr-8">
      <div v-if="$store?.state?.me?.administrator || (useMe && useMe().data?.value?.administrator)">
        <button @click="openCreate" class="rounded bg-blue-600 px-4 py-2 text-white">
          Créer un challenge
        </button>
      </div>
    </div>
    <div v-if="isFetching">Loading challenges...</div>
    <div v-else v-for="tag in Object.keys(challenges)" class="">
      <h4
        class="my-4 flex justify-center text-2xl font-extrabold tracking-wider uppercase md:text-3xl"
      >
        {{ tag }}
      </h4>
      <div class="flex flex-row p-4">
        <div v-for="challenge in challenges[tag]">
          <ChallengeCard :challenge="challenge" />
        </div>
      </div>
    </div>
  </div>
</template>
