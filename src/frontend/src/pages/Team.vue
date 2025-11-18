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
const { data: me } = useMe();
const teamRef = computed(() => me?.team ?? null);
const { data: members, isFetching } = useListTeamMembersQuery(teamRef, {
  enabled: teamRef.value != null,
});
const newTeam = ref('');
async function save() {
  try {
    let resp = await api.post('/teams/', { team_name: newTeam.value });
    await refetchMe();
  } catch (e) {
    console.error('Failed to create team ', e);
  } finally {
  }
}
</script>

<template>
  <div class="mb-16 bg-zinc-100 py-24 text-center text-4xl font-bold">
    <h1>Équipe</h1>
  </div>

  <!-- WRAPPER CENTRÉ -->
  <div class="mx-auto w-full max-w-2xl text-left">
    <!-- important ici -->

    <div v-if="me?.team" class="space-y-4 py-4">
      <div v-if="isFetching">A la recherche de l'équipage...</div>

      <div v-else>
        <div class="font-barlow text-lg font-bold">
          {{ me.team }}
        </div>

        <div
          v-for="teamMember in members"
          :key="teamMember.username"
          class="flex items-center gap-2 py-2"
        >
          <span>{{ teamMember.username }}</span>
          <span v-if="teamMember.is_captain">
            <font-awesome-icon :icon="['fa', 'anchor']" class="text-2xl" />
          </span>
        </div>
      </div>
    </div>

    <div v-else class="space-y-3 py-4">
      <span class="font-semibold">Vous pourriez être capitaine !</span>

      <div class="flex flex-col space-y-2">
        <label class="font-medium">Nom de l'équipe</label>
        <input v-model="newTeam" class="w-full rounded border p-2" />
        <button @click="save" class="w-fit rounded bg-blue-500 px-4 py-2 text-white">
          Enregistrer
        </button>
      </div>
    </div>
  </div>
</template>
