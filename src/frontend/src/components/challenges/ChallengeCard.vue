<script setup lang="ts">
import ChallengeModalCard from '@/components/challenges/ChallengeModalCard.vue';
import type { Challenge } from '@/components/challenges/composables/challenges';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import { toRefs } from 'vue';


const props = defineProps<{challenge: Challenge}>();
const { challenge } = toRefs(props);

const dialog = useDialogStore();

function openModal() {
  dialog.show(ChallengeModalCard, {challenge: challenge});
}
</script>

<template>
  <div class="h-60 w-[400px] bg-[#2E78A7] rounded-2xl flex justify-center items-center">
    <div class="flex flex-col items-center">
      <span 
        @click="openModal()"
        class="text-2xl text-white font-barlow font-bold cursor-pointer"
      >
        {{ challenge.title }}
      </span>
      <span class="text-white">{{ challenge.points }} points</span>
    
    </div>
  </div>
</template>