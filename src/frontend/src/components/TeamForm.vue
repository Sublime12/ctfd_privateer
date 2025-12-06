<script setup lang="ts">
import { toRefs, ref, shallowRef, watch, computed } from 'vue';
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome';
import { library } from '@fortawesome/fontawesome-svg-core';
import { faTags, faAnchor, faTrash } from '@fortawesome/free-solid-svg-icons';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import {
  useListTeamMembersQuery,
  useCreateTeamMutation,
  useLeaveTeamMutation,
  useKickFromTeamMutation,
} from '@/components/teams/composables/teams';
import { useMe } from '@/core/auth';
import { useQueryClient } from '@tanstack/vue-query';
import JoinTeamModal from '@/components/teams/JoinTeamModal.vue';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import ConfirmDialog from '@/components/dialogs/ConfirmDialog.vue';
import { Table, TableBody, TableCaption, TableHead, TableHeader } from '../components/ui/table';
import TableRow from '../components/ui/table/TableRow.vue';
import TableCell from '../components/ui/table/TableCell.vue';

library.add(faTags, faAnchor, faTrash);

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
        if (err?.response?.status === 409) {
          leaveErrorMsg.value = `Vous n'etes plus membre de cette équipe. Il est recommandé de se reconnecter`;
        } else {
          leaveErrorMsg.value = "Erreur lors de la tentative de quitter l'équipe";
        }
      }
    },
  });
}

const teamKick = useKickFromTeamMutation();
const kickErrorMsg = shallowRef('');
async function tryKick(memberUsername) {
  dialog.show(ConfirmDialog, {
    message: `Veuillez confirmer le retrait de ${memberUsername}?`,
    confirmText: 'Retirer',
    cancelText: 'Annuler',
    onConfirm: async () => {
      kickErrorMsg.value = '';
      try {
        console.log('Kicking ', memberUsername);
        await teamKick.mutateAsync({ teamName: me.value.team, memberName: memberUsername });
        queryClient.invalidateQueries(['me']);
      } catch (err: any) {
        console.log(err);
        if (err?.response?.status === 409) {
          kickErrorMsg.value = `Vous n'etes plus membre de cette équipe. Il est recommandé de se reconnecter`;
        } else {
          kickErrorMsg.value = "Erreur lors de la tentative de quitter l'équipe";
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
  <div class="mx-auto flex max-w-6xl flex-col items-center justify-center">
    <div v-if="me?.team" class="max-w-6xl flex-col justify-center">
      <div v-if="isFetching">A la recherche de l'équipage...</div>

      <Table v-else>
        <TableCaption>Membres de {{ me.team }}</TableCaption>
        <TableHeader>
          <TableRow>
            <TableHead></TableHead>
            <TableHead>Équipier</TableHead>
            <TableHead></TableHead>
          </TableRow>
        </TableHeader>
        <TableBody class="text-lg">
          <TableRow v-for="teamMember in members" :key="teamMember.username">
            <TableCell class="font-medium">
              <font-awesome-icon
                @click="tryKick(teamMember.username)"
                v-if="me.team_captain && teamMember.username != me.username"
                :icon="['fa', 'trash']"
                class="cursor-pointer text-2xl"
                :style="{ color: 'var(--color-destructive)' }"
              />
            </TableCell>
            <TableCell class="font-medium">
              {{ teamMember.username }}
            </TableCell>
            <TableCell>
              <font-awesome-icon
                v-if="teamMember.is_captain"
                :icon="['fa', 'anchor']"
                class="text-2xl"
              />
            </TableCell>
          </TableRow>
        </TableBody>
      </Table>
      <span
        v-if="!!kickErrorMsg"
        class="error-message"
        :style="{ color: 'var(--color-destructive)' }"
        >{{ kickErrorMsg }}</span
      >
    </div>
    <div v-else class="space-y-3 py-4">
      <div class="flex flex-row space-y-2">
        <span class="font-semibold">Vous n'êtes pas actuellemement membre d'une équipe.</span>
      </div>

      <div class="flex flex-col space-y-2">
        <Label for="name">Devenez capitaine!</Label>
        <Input id="name" v-model="newTeam" placeholder="Nom d'équipe" />
        <span v-if="isError" class="error-message text-red-500">{{
          error.response.data.detail
        }}</span>
      </div>
      <Button @click="createTeam"> Enregistrer </Button>
    </div>
    <div v-if="me?.team" class="mt-4 mb-4 max-w-6xl flex-col justify-center">
      <span v-if="isError" class="error-message" :style="{ color: 'var(--color-destructive)' }">{{
        leaveErrorMsg
      }}</span>
      <button
        @click="tryLeave"
        class="w-fit cursor-pointer rounded px-4 py-2"
        :style="{ color: 'var(--color-accent)', backgroundColor: 'var(--color-destructive)' }"
      >
        Quitter le navire
      </button>
    </div>
    <div
      @click="openModal()"
      role="button"
      tabindex="0"
      @keydown.enter="openModal()"
      :class="['m-4 flex cursor-pointer flex-col items-center justify-center rounded-2xl']"
    >
      <Button @click.stop="openModal()" type="button"> Rejoindre une équipe </Button>
    </div>
  </div>
</template>
