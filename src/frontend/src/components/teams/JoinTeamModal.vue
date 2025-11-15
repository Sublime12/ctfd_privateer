<script setup lang="ts">
import { ref, computed, watch } from 'vue';
import { useFuse } from '@vueuse/integrations/useFuse';
import { useTeamListQuery, useJoinTeamMutation } from '@/components/teams/composables/teams';
import { Table, TableBody, TableCaption, TableHead, TableHeader } from '../ui/table';
import TableRow from '../ui/table/TableRow.vue';
import TableCell from '../ui/table/TableCell.vue';

const props = defineProps<{ open: boolean }>();
const emit = defineEmits(['close']);

const teamQuery = ref('');
const errorMessage = ref('');

const { data: teams, isLoading } = useTeamListQuery();
const joinMutation = useJoinTeamMutation();
const joining = joinMutation.isPending;
const reactiveTeams = computed(() => teams.value ?? []);
const { results } = useFuse(reactiveTeams, {
  fuseOptions: {
    keys: ['name'],
    threshold: 0.4,
  },
  query: teamQuery, // 🔥 bind input text to Fuse
  matchAllWhenSearchEmpty: true,
});
const filteredTeams = computed(() => {
  if (!teamQuery.value) return reactiveTeams.value;
  const r = results?.value ?? [];
  r.forEach((res) => console.log(res));
  return r.map((res) => res.item);
});
watch([reactiveTeams, filteredTeams], ([teamsVal, filteredVal]) => {
  console.log('teamsSource:', teamsVal);
  console.log('filteredTeams:', filteredVal);
});

async function tryJoin(name: string) {
  errorMessage.value = '';
  console.log('trying to join ', name);

  try {
    await joinMutation.mutateAsync(name);
    emit('close');
  } catch (err: any) {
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
.modal-backdrop {
  /* styling omitted for brevity */
}
.modal {
  /* styling omitted for brevity */
}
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
  <div v-if="open" class="modal-backdrop">
    <div class="modal">
      <h2>À bord!</h2>

      <input v-model="teamQuery" placeholder="Type team name…" />

      <button
        :disabled="joining"
        class="mr-2 rounded bg-blue-500 px-3 py-1 text-white"
        @click="tryJoin(teamQuery)"
      >
        Rejoindre {{ teamQuery }}
      </button>

      <p v-if="errorMessage" class="error">
        {{ errorMessage }}
      </p>

      <hr />

      <div v-if="isLoading">Loading teams…</div>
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

      <button @click="close" class="mr-2 rounded bg-red-500 px-3 py-1 text-white">Annuler</button>
    </div>
  </div>
</template>
