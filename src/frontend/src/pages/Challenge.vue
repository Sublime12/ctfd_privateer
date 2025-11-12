<script setup lang="ts">
import ChallengeCard from '@/components/challenges/ChallengeCard.vue';
import { useListChallengesQuery } from '@/components/challenges/composables/challenges';
import scoreboardHeader from '@/assets/img/challenge_header.png';
import HeaderPage from '@/components/HeaderPage.vue';
const { data: challenges, isFetching } = useListChallengesQuery();
</script>

<template>
  <HeaderPage
    :bg-src="scoreboardHeader"
    title="SCOREBOARD"
    height-class="h-[720px]"
    bg-fit="cover"
    :overlay="true"
    align="center"
  />

  <div class="flex flex-col flex-wrap items-center justify-center space-y-2 space-x-2 py-4">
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
