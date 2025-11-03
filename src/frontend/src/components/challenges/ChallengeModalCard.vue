<script setup lang="ts">
import { Challenge } from '@/components/challenges/composables/challenges';
import { toRefs } from 'vue';


const props = defineProps<{challenge: Challenge}>();
const { challenge } = toRefs(props);
</script>
<template>
  <div>
    <h2 class="font-barlow text-5xl font-bold">{{ challenge.title }}</h2>
    <div class="flex">
      <span v-for="tag in challenge.tags">{{ tag }}-</span>
    </div>
    <div 
      class="text-md pt-3"
    >{{ challenge.description }}</div>

    <!-- Je laisse le formulaire comme ca -->
    <!-- dans une prochaine mr, on va ajouter la logique pour soumettre les flags -->
    <form method="post" class="pt-3">
      <div class="flex justify-between items-end space-x-3">
        <div class="flex flex-col w-1/2">
          <label for="submission">Entrez le flag</label>
          <input
            class="w-full h-10 border-2 border-gray-200 rounded-md focus:outline-blue-400"
            placeholder=""
            type=""
            name="submission"
            id="submission"
          >
        </div>
        <button
          class="border-2 bg-blue-400 h-10 w-1/2 rounded-md font-medium text-white hover:bg-gray-100 hover:text-blue-400 hover:border-blue-400 transition ease-in-out cursor-not-allowed"
          type="button"
        >Verifier</button>
      </div>
    </form>
  </div>
</template>