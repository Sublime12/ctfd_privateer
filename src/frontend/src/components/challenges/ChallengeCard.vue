<script setup lang="ts">
import ChallengeModalCard from '@/components/challenges/ChallengeModalCard.vue';
import type { Challenge } from '@/components/challenges/composables/challenges';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import { toRefs } from 'vue';

const props = defineProps<{ challenge: Challenge }>();
const { challenge } = toRefs(props);

const dialog = useDialogStore();

function openModal() {
  dialog.show(ChallengeModalCard, { challenge: challenge });
}
</script>

<template>
  <div class="flex h-60 w-[400px] items-center justify-center rounded-2xl bg-[#2E78A7]">
    <div class="flex flex-col items-center">
      <span @click="openModal()" class="font-barlow cursor-pointer text-2xl font-bold text-white">
        {{ challenge.title }}
      </span>
      <span class="text-white">{{ challenge.points }} points</span>
    </div>
  </div>
</template>
