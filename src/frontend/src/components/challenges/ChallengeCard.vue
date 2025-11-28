<script setup lang="ts">
import ChallengeModalCard from '@/components/challenges/ChallengeModalCard.vue';
import ConfirmDialog from '@/components/dialogs/ConfirmDialog.vue';
import { useDeleteChallengeMutation } from '@/components/challenges/composables/challenges';
import type { Challenge } from '@/components/challenges/composables/challenges';
import { Input } from '@/components/ui/input';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import { toRefs, computed } from 'vue';
import { useMe } from '@/core/auth';
import { useCheckChallengeSolvedQuery } from '@/components/challenges/composables/challenges';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';
import { Label } from '@/components/ui/label';

import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

const props = defineProps<{ challenge: Challenge }>();
const { challenge } = toRefs(props);

const dialog = useDialogStore();
const meQuery = useMe();
const isAdmin = computed(() => !!meQuery.data.value?.administrator);

const hiddenGray = 'rgb(131 131 131 / 0.9)';

const solvedQuery = useCheckChallengeSolvedQuery(
  challenge,
  computed(() => !!meQuery.data.value),
);
const isSolved = computed(() => !!solvedQuery.data?.value?.is_valid);

const cardClass = computed(() => {
  if (isSolved.value) return 'bg-green-600 text-white';
  return challenge.value.visible ? 'bg-[#2E78A7] text-white' : 'bg-gray-300';
});

const cardStyle = computed(() => {
  if (!challenge.value.visible && !isSolved.value) return { color: hiddenGray };
  return {};
});

const textColorClass = computed(() => {
  return isSolved.value || challenge.value.visible ? 'text-white' : 'text-gray-700';
});

const tagInlineStyle = computed(() => {
  if (isSolved.value || challenge.value.visible) {
    return {
      borderColor: 'rgb(59 130 246 / 1)',
      color: 'rgb(29 78 216 / 1)',
      backgroundColor: 'rgb(239 246 255 / 1)',
    };
  }
  return { borderColor: hiddenGray, color: hiddenGray, backgroundColor: 'transparent' };
});

function openModal() {
  dialog.show(ChallengeModalCard, { challenge: challenge });
}

function openEditModal() {
  dialog.show(ChallengeModalCard, { challenge: challenge, editMode: true });
}

const deleteMutation = useDeleteChallengeMutation();

function openDelete() {
  dialog.show(ConfirmDialog, {
    message: `Êtes-vous sûrs que vous voulez supprimer le challenge ${challenge.value.name}?`,
    confirmText: 'Supprimer',
    cancelText: 'Annuler',
    onConfirm: async () => {
      try {
        await deleteMutation.mutateAsync(challenge.value.id);
      } catch (err) {
        console.error('Failed to delete challenge', err);
      }
    },
  });
}
</script>

<template>
  <Dialog>
    <DialogTrigger>Open</DialogTrigger>
    <DialogContent>
      <DialogHeader>
        <Tabs default-value="challenge">
          <TabsList>
            <TabsTrigger value="challenge"> Challenge </TabsTrigger>
            <TabsTrigger value="solves"> Solves </TabsTrigger>
            <TabsTrigger value="instances"> Instances </TabsTrigger>
          </TabsList>
          <TabsContent value="challenge">
            <DialogTitle class="mt-2 text-2xl font-bold"> Cookie Wizard </DialogTitle>
            Tu dois répondre à une série d'équations générées aléatoirement... très vite. nc
            fastmath.ctf-node.net 5051

            <form action="" class="mt-4">
              <Label class="mb-2 font-medium" for="flag">Entrer un flag</Label>
              <div class="flex gap-2">
                <Input type="text" id="flag" />
                <Button variant="secondary">Vérifier</Button>
              </div>
            </form>
          </TabsContent>
        </Tabs>
      </DialogHeader>
    </DialogContent>
  </Dialog>

  <div
    @click="openModal()"
    role="button"
    tabindex="0"
    @keydown.enter="openModal()"
    :class="[
      'm-4 flex h-60 w-[400px] cursor-pointer items-center justify-center rounded-2xl',
      cardClass,
    ]"
    :style="cardStyle"
  >
    <div class="flex flex-col items-center">
      <span :class="['font-barlow text-2xl font-bold', textColorClass]">
        {{ challenge.name }}
      </span>
      <span :class="textColorClass">{{ challenge.points }} points</span>

      <div class="mt-3 flex flex-row items-center gap-2">
        <span
          v-for="tag in challenge.tags"
          :key="tag"
          :class="['rounded-md border px-3 py-0.5 text-sm font-medium', 'shadow-sm']"
          :style="tagInlineStyle"
          style="min-width: 40px; text-align: center"
        >
          {{ tag }}
        </span>
      </div>
      <div v-if="isAdmin" class="mt-4 mb-4 w-full">
        <div
          class="w-full border-t"
          :class="challenge.visible ? 'border-white/30' : 'border-gray-300'"
        />
      </div>
      <div class="flex items-center gap-3">
        <button
          v-if="isAdmin"
          @click.stop="openEditModal()"
          class="cursor-pointer rounded-md bg-white/90 px-3 py-1 text-sm font-medium text-black hover:bg-white"
          type="button"
        >
          Modifier
        </button>
        <button
          v-if="isAdmin"
          @click.stop="openDelete()"
          class="cursor-pointer rounded-md bg-red-600 px-3 py-1 text-sm font-medium text-white hover:bg-red-500"
          type="button"
        >
          Supprimer
        </button>
      </div>
    </div>
  </div>
</template>
