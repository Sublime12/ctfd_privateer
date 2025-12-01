<script setup lang="ts">
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';
import { onMounted, onBeforeUnmount } from 'vue';

const store = useDialogStore();

function onKey(e: KeyboardEvent) {
  if (e.key === 'Escape' && store.state.isOpen) {
    store.close();
  }
}

onMounted(() => window.addEventListener('keydown', onKey));
onBeforeUnmount(() => window.removeEventListener('keydown', onKey));
</script>

<template>
  <div>
    <div
      v-if="store.state.isOpen"
      class="fixed inset-0 z-50 flex items-center justify-center"
      role="dialog"
      aria-modal="true"
    >
      <!-- Backdrop -->
      <div
        class="fixed inset-0 bg-black/50 backdrop-blur-xs"
        @click="store.close()"
        aria-hidden="true"
      ></div>

      <!-- Dialog box -->
      <div
        class="relative z-10 mx-4 w-full max-w-2xl overflow-auto rounded-lg bg-white shadow-xl sm:mx-6"
      >
        <!-- Close button -->
        <button
          @click="store.close()"
          class="absolute top-4 right-4 flex h-8 w-8 cursor-pointer items-center justify-center rounded-full text-gray-500 transition hover:bg-gray-200 hover:text-gray-900"
          aria-label="Close"
        >
          <span class="text-lg">✕</span>
        </button>

        <!-- Content area -->
        <div class="p-6">
          <component
            v-if="store.state.payload?.component"
            :is="store.state.payload.component"
            v-bind="store.state.payload.props ?? {}"
          />
        </div>
      </div>
    </div>
  </div>
</template>
