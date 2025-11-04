<script setup lang="ts">
import ChallengeCard from '@/components/challenges/ChallengeCard.vue';
import { Challenge, listChallenges, useListChallengesQuery } from '@/components/challenges/composables/challenges';
import { computed, onMounted } from 'vue';


const { data: challenges, isFetching } = useListChallengesQuery();
</script>

<template>
  <div 
    class="bg-gray-200 flex justify-center items-center h-[720px] bg-[url(src/img/challenge_header.png)] bg-contain bg-center"
  >
    <div
      class="font-bold text-6xl text-white font-barlow"  
    >CHALLENGES</div>
  </div>

  <div
    class="flex flex-wrap justify-center py-4 space-x-2 space-y-2"
  >
    <div v-if="isFetching">
      Loading challenges...
    </div>
    <div 
      v-else 
      v-for="challenge in challenges"
    >
      <ChallengeCard :challenge="challenge"/>
    </div>
  </div>
</template>
