<script setup lang="ts">
import { useListTeamMembers } from '@/components/auth/composables/user';
const { data: teamMembers, isFetching } = useListTeamMembers();
</script>

<template>
  <div
    class="flex h-[720px] items-center justify-center bg-gray-200 bg-[url(../assets/img/challenge_header.png)] bg-contain bg-center"
  >
    <div class="font-barlow text-6xl font-bold text-white">PROFILE</div>
  </div>

  <div class="flex flex-col flex-wrap items-center justify-center space-y-2 space-x-2 py-4">
    <div v-if="isFetching">Loading team...</div>
    <div v-else v-for="teamMember in teamMembers" class="">
      <div class="flex flex-col p-4">
        <span>{{ teamMember.username }}</span>
        <span v-if="teamMember.isCaptain">&nbsp;Captain</span>
      </div>
    </div>
  </div>
</template>
