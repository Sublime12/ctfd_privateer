<script setup lang="ts">
import { toRefs, ref, shallowRef, watch, computed } from 'vue';
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome';
import { library } from '@fortawesome/fontawesome-svg-core';
import { faTags, faAnchor } from '@fortawesome/free-solid-svg-icons';
library.add(faTags, faAnchor);
import api from '@/core/api';
import {
  useListTeamMembersQuery,
  useCreateTeamMutation,
  useLeaveTeamMutation,
} from '@/components/teams/composables/teams';
import { useMe } from '@/core/auth';
import { useQueryClient } from '@tanstack/vue-query';
import JoinTeamModal from '@/components/teams/JoinTeamModal.vue';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import ConfirmDialog from '@/components/dialogs/ConfirmDialog.vue';

const dialog = useDialogStore();
const queryClient = useQueryClient();
const { data: me } = useMe();
const membersQuery = useListTeamMembersQuery(computed(() => me?.value?.team));
const members = membersQuery.data;
const isFetching = membersQuery.isFetching;
const newTeam = ref('');
const { mutateAsync: teamCreate, isLoading, isError, error } = useCreateTeamMutation();

async function createTeam() {
  const teamCreated = await teamCreate({
    teamName: newTeam.value,
  });
}

const teamLeave = useLeaveTeamMutation();
const leaveErrorMsg = shallowRef('');
async function tryLeave() {
  dialog.show(ConfirmDialog, {
    message: `Veuillez confirmer votre retrait de l'équipage ${me.value.team}?`,
    confirmText: 'Quitter',
    cancelText: 'Annuler',
    onConfirm: async () => {
      leaveErrorMsg.value = '';
      console.log('trying to leave ', me.value.team);

      try {
        await teamLeave.mutateAsync(me.value.team);
        queryClient.invalidateQueries(['me']);
      } catch (err: any) {
        console.log(err);
        if (err?.response?.status === 490) {
          leaveErrorMsg.value = `Vous n'etes plus membre de cette équipe. Il est recommandé de se reconnecter`;
        } else {
          leaveErrorMsg.value = "Erreur lors de la tentative de quitter l'équipe";
        }
      }
    },
  });
}

function openModal() {
  dialog.show(JoinTeamModal, { team: me.team }, { dialogType: 'join-team' });
}

const showJoin = ref(false);
</script>

<template>
  <div class="mb-16 bg-zinc-100 py-24 text-center text-4xl font-bold">
    <h1>Équipe</h1>
  </div>

  <div class="mx-auto w-full max-w-2xl text-left">
    <div v-if="me?.team" class="items-center space-y-4 py-4 text-center">
      <div v-if="isFetching">A la recherche de l'équipage...</div>

      <div v-else>
        <div class="font-barlow text-center text-3xl text-lg font-bold">
          {{ me.team }}
          <span v-if="me.team_captain">
            <font-awesome-icon :icon="['fa', 'anchor']" class="text-2xl" />
          </span>
        </div>

        <div class="font-barlow flex flex-col items-center gap-2 py-2 text-center">
          <div v-for="teamMember in members" :key="teamMember.username" class="flex">
            <span>{{ teamMember.username }}</span>
            <span v-if="teamMember.is_captain">
              <font-awesome-icon :icon="['fa', 'anchor']" class="text-2xl" />
            </span>
          </div>
        </div>
        <div>
          <span v-if="isError" class="error-message text-red-500">{{ leaveErrorMsg }}</span>
          <button @click="tryLeave" class="w-fit rounded bg-red-500 px-4 py-2 text-white">
            Quitter le navire
          </button>
        </div>
      </div>
    </div>
    <div v-else class="space-y-3 py-4">
      <div class="flex flex-row space-y-2">
        <span class="font-semibold">Vous n'êtes pas actuellemement membre d'une équipe.</span>
      </div>

      <div class="flex flex-col space-y-2">
        <label class="font-medium">Devenez capitaine!</label>
        <input
          v-model="newTeam"
          class="w-full rounded border p-2 placeholder-gray-500"
          placeholder="Nom d'équipe"
        />
        <span v-if="isError" class="error-message text-red-500">{{
          error.response.data.detail
        }}</span>
        <button @click="createTeam" class="w-fit rounded bg-blue-500 px-4 py-2 text-white">
          Enregistrer
        </button>
      </div>
    </div>
    <div
      @click="openModal()"
      role="button"
      tabindex="0"
      @keydown.enter="openModal()"
      :class="['m-4 flex cursor-pointer items-center justify-center rounded-2xl']"
    >
      <button
        @click.stop="openModal()"
        class="w-fit cursor-pointer rounded bg-blue-500 px-4 py-2 text-white"
        type="button"
      >
        Rejoindre une equipe
      </button>
    </div>
  </div>
</template>
