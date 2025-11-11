<script setup lang="ts">
import { Challenge } from '@/components/challenges/composables/challenges';
import { toRefs } from 'vue';

const props = defineProps<{ challenge: Challenge }>();
const { challenge } = toRefs(props);
</script>
<template>
  <div>
    <h2 class="font-barlow text-5xl font-bold">{{ challenge.title }}</h2>
    <div class="flex">
      <span v-for="tag in challenge.tags">{{ tag }}-</span>
    </div>
    <div class="text-md pt-3">{{ challenge.description }}</div>

    <!-- Je laisse le formulaire comme ca -->
    <!-- dans une prochaine mr, on va ajouter la logique pour soumettre les flags -->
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
  </div>
</template>
