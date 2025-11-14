<script setup lang="ts">
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import { defineProps } from 'vue';

const props = defineProps<{
  message: string;
  confirmText?: string;
  cancelText?: string;
  onConfirm?: () => Promise<void> | void;
}>();

const dialog = useDialogStore();

async function confirm() {
  try {
    if (props.onConfirm) await props.onConfirm();
  } finally {
    dialog.close();
  }
}

function cancel() {
  dialog.close();
}
</script>

<template>
  <div>
    <h3 class="text-xl font-bold mb-2">Confirmation</h3>
    <p class="mb-4">{{ message }}</p>
    <div class="flex justify-end gap-2">
      <button @click="cancel" class="rounded bg-gray-200 px-3 py-1">{{ cancelText ?? 'Annuler' }}</button>
      <button @click="confirm" class="rounded bg-red-600 px-3 py-1 text-white">{{ confirmText ?? 'Supprimer' }}</button>
    </div>
  </div>
</template>
