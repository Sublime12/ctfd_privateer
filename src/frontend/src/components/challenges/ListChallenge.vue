<script setup lang="ts">
import ChallengeCard from '@/components/challenges/ChallengeCard.vue';
import challengeHeader from '@/img/challenge_header.png';
import HeaderPage from '../../components/HeaderPage.vue';
import {
  Challenge,
  listChallenges,
  useListChallengesQuery,
} from '@/components/challenges/composables/challenges';
import { computed, onMounted } from 'vue';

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

  <div class="flex flex-wrap justify-center space-y-2 space-x-2 py-4">
    <div v-if="isFetching">Loading challenges...</div>
    <div v-else v-for="challenge in challenges">
      <ChallengeCard :challenge="challenge" />
    </div>
  </div>
</template>
