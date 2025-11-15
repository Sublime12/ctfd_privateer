<script setup lang="ts">
import { toRefs, ref, watch, computed } from 'vue';
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome';
import { library } from '@fortawesome/fontawesome-svg-core';
import { faTags, faAnchor } from '@fortawesome/free-solid-svg-icons';
library.add(faTags, faAnchor);
import api from '@/core/api';
import { useListTeamMembersQuery } from '@/components/teams/composables/teams';
import { useMe, useManager } from '@/core/auth';
import { useQueryClient } from '@tanstack/vue-query';
const queryClient = useQueryClient();
const { team } = useMe();
const { updateMe, refetchMe } = useManager();
const editedTeam = ref(team.value);
const { data: members, isFetching } = useListTeamMembersQuery(editedTeam);
interface Team {
  name: String;
}
watch(team, (newTeam) => {
  editedTeam.value = newTeam;
});
async function save() {
  try {
    const payload = { team_name: editedTeam.value };

    let resp = await api.post('/teams/', payload);

    udpateMe({ team: editedTeam.value });
    await refetchMe();
  } catch (e) {
    console.error('Failed to create team ', e);
  } finally {
  }
}
</script>

<template>
  <div class="font-barlow text-6xl font-bold">TEAM</div>
  <div
    v-if="team"
    class="flex flex-col flex-wrap items-center justify-center space-y-2 space-x-2 py-4"
  >
    <div v-if="isFetching">A la recherche de l'équipage...</div>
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
    <span>Vous pourriez être capitaine!</span>
    <div class="flex flex-col space-y-2">
      <label class="font-medium">Nom</label>
      <input v-model="editedTeam" class="rounded border p-2" />
      <div class="pt-3">
        <button @click="save" class="mr-2 rounded bg-blue-500 px-3 py-1 text-white">
          Enregistrer
        </button>
      </div>
    </div>
  </div>
</template>
