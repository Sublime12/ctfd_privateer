<script setup lang="ts">
import { ref, shallowRef, computed, watch } from 'vue';
import { useQueryClient } from '@tanstack/vue-query';
import { useFuse } from '@vueuse/integrations/useFuse';
import { useTeamListQuery, useJoinTeamMutation } from '@/components/teams/composables/teams';
import { Table, TableBody, TableCaption, TableHead, TableHeader } from '../ui/table';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import TableRow from '../ui/table/TableRow.vue';
import TableCell from '../ui/table/TableCell.vue';

const queryClient = useQueryClient();
const emit = defineEmits(['close']);
const store = useDialogStore();

const teamQuery = ref('');
const errorMessage = shallowRef('');

const { data: teams, isLoading } = useTeamListQuery();
const joinMutation = useJoinTeamMutation();
const joining = joinMutation.isPending;
const reactiveTeams = computed(() => teams.value ?? []);
const filteredTeams = computed(() => {
  if (!teamQuery.value) return reactiveTeams.value;
  const searchPattern = new RegExp(teamQuery.value, 'gi');
  return reactiveTeams.value.filter((res) => { return res.name.match(searchPattern) })
});


async function tryJoin(name: string) {
  errorMessage.value = '';
  console.log('trying to join ', name);

  try {
    await joinMutation.mutateAsync(name);
    store.close();
    queryClient.invalidateQueries(['me']);
  } catch (err: any) {
    console.log(err);
    if (err?.response?.status === 404) {
      errorMessage.value = `Team '${name}' does not exist.`;
    } else if (err?.response?.status === 403) {
      errorMessage.value = 'You are not allowed to join this team.';
    } else {
      errorMessage.value = 'Failed to join team.';
    }
  }
}

function close() {
  teamQuery.value = '';
  errorMessage.value = '';
  emit('close');
}
</script>

<style scoped>
.team-row {
  display: flex;
  justify-content: space-between;
  padding: 4px 0;
}
.error {
  color: red;
  margin: 8px 0;
}
</style>
<template>
  <div class="modal-backdrop">
    <div class="modal h-[720px]">
      <input v-model="teamQuery" placeholder="Filtrer les équipes..." />

      <!-- <button
        :disabled="joining"
        class="mr-2 rounded bg-blue-500 px-3 py-1 text-white"
        @click="tryJoin(teamQuery)"
      >
        Rejoindre {{ teamQuery }}
      </button> -->

      <p v-if="errorMessage" class="error">
        {{ errorMessage }}
      </p>

      <hr />

      <div v-if="isLoading">Loading teams…</div>
      <div v-else-if="!!!teams">
        Aucune équipe n'a été trouvée pour le CTF?
      </div>
      <Table v-else>
        <TableCaption>Équipages disponibles</TableCaption>
        <TableHeader>
          <TableRow>
            <TableHead></TableHead>
            <TableHead> Nom </TableHead>
            <TableHead> # Membres</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody class="text-lg">
          <TableRow v-for="t in filteredTeams" :key="t.name">
            <TableCell class="font-medium">
              <button
                :disabled="joining"
                class="mr-2 rounded bg-blue-500 px-3 py-1 text-white"
                @click="tryJoin(t.name)"
              >
                Join
              </button>
            </TableCell>
            <TableCell class="font-medium">
              {{ t.name }}
            </TableCell>
            <TableCell>
              {{ t.member_count }}
            </TableCell>
          </TableRow>
        </TableBody>
      </Table>
    </div>
  </div>
</template>
