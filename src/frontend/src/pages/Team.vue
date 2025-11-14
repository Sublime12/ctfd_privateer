<script setup lang="ts">
import { useListTeamMembersQuery } from '@/components/auth/composables/user';
import { useMe } from '@/core/auth';
const { team } = useMe();
const { data: teamMembers, isFetching } = useListTeamMembersQuery(team);
</script>

<template>
  <div class="font-barlow text-6xl font-bold">TEAM</div>
  <div
    v-if="team"
    class="flex flex-col flex-wrap items-center justify-center space-y-2 space-x-2 py-4"
  >
    <div v-if="isFetching">Loading team...</div>
    <div v-else>
      <span>{{ team }}</span>
      <div v-for="teamMember in teamMembers" class="">
        <div class="flex flex-col p-4">
          <span>{{ teamMember.username }}</span>
          <span v-if="teamMember.isCaptain">&nbsp;Captain</span>
        </div>
      </div>
    </div>
  </div>
  <div v-else>
    <span>You are not currently part of a team.</span>
  </div>
</template>
