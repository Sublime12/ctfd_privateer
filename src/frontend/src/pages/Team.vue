<script setup lang="ts">
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome';
import { library } from '@fortawesome/fontawesome-svg-core';
import { faTags, faAnchor } from '@fortawesome/free-solid-svg-icons';
library.add(faTags, faAnchor);
import { useListTeamMembersQuery } from '@/components/teams/composables/teams';
import { useMe } from '@/core/auth';
const { team } = useMe();
const { data: members, isFetching } = useListTeamMembersQuery(team);
</script>

<template>
  <div class="font-barlow text-6xl font-bold">TEAM</div>
  <div
    v-if="team"
    class="flex flex-col flex-wrap items-center justify-center space-y-2 space-x-2 py-4"
  >
    <div v-if="isFetching">Loading team...</div>
    <div v-else>
      <div class="flex items-center justify-center">
        <span class="font-barlow text-lg font-bold">{{ team }}</span>
      </div>
      <div v-for="teamMember in members" class="">
        <div class="flex items-center justify-center py-4">
          <span>{{ teamMember.username }}</span>
          <span v-if="teamMember.is_captain"
            ><font-awesome-icon :icon="['fa', 'anchor']" class="text-2xl"
          /></span>
        </div>
      </div>
    </div>
  </div>
  <div v-else>
    <span>You are not currently part of a team.</span>
  </div>
</template>
