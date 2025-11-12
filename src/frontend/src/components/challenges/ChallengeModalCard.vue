<script setup lang="ts">
import {
  Challenge,
  useCheckChallengeSolvedQuery,
  useCheckFlagMutation,
  useSubmitFlagMutation,
} from '@/components/challenges/composables/challenges';
import { computed, onMounted, ref, toRefs, watch } from 'vue';

const props = defineProps<{ challenge: Challenge }>();
const { challenge } = toRefs(props);

const flag = ref('');

const { mutateAsync: submitFlag } = useSubmitFlagMutation();

const { data: submissionStatus, refetch } = useCheckChallengeSolvedQuery(challenge);
const isValidFlag = computed(() => {
  console.log('sub status: ', submissionStatus.value);
  if (!submissionStatus.value) {
    return false;
  }
  return submissionStatus.value.is_valid;
});

async function handleFlagUpdate() {
  await submitFlag({ flag: flag.value, challengeId: challenge.value.id });
  await refetch();
}
</script>
<template>
  <div>
    <h2 class="font-barlow text-3xl font-bold">{{ challenge.name }}</h2>
    <div class="flex">
      <span v-for="tag in challenge.tags">{{ tag }}-</span>
    </div>
    <div class="text-md pt-3">{{ challenge.description }}</div>

    <form method="post" class="pt-3">
      <div class="flex items-end justify-between space-x-3" v-if="!isValidFlag">
        <div class="flex w-1/2 flex-col">
          <label for="submission">Entrez le flag</label>
          <input
            class="h-10 w-full rounded-md border-2 border-gray-200 focus:outline-blue-400"
            placeholder=""
            type=""
            name="submission"
            id="submission"
            v-model="flag"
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
  </div>
</template>
