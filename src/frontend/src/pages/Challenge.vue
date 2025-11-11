<script setup lang="ts">
import ChallengeCard from '@/components/challenges/ChallengeCard.vue';
import challengeHeader from '@/assets/img/challenge_header.png';
import HeaderPage from '@/components/HeaderPage.vue';
import { useListChallengesQuery } from '@/components/challenges/composables/challenges';
const { data: challenges, isFetching } = useListChallengesQuery();
</script>

<template>
  <HeaderPage
    :bg-src="challengeHeader"
    title="CHALLENGES"
    height-class="h-[720px]"
    bg-fit="cover"
    :overlay="true"
    align="center"
  />
  <div
    class="flex h-[720px] items-center justify-center bg-gray-200 bg-[url(../assets/img/challenge_header.png)] bg-contain bg-center"
  >
    <div class="font-barlow text-6xl font-bold text-white">CHALLENGES</div>
  </div>

  <div class="flex flex-wrap justify-center space-y-2 space-x-2 py-4">
    <div v-if="isFetching">Loading challenges...</div>
    <div v-else v-for="challenge in challenges">
      <ChallengeCard :challenge="challenge" />
    </div>
  </div>
</template>
