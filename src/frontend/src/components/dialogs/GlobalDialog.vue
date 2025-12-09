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
        class="bg-background relative z-10 mx-4 w-full max-w-sm overflow-auto rounded-lg shadow-xl sm:mx-6"
      >
        <!-- Close button -->
        <button
          @click="store.close()"
          class="absolute top-3 right-3 cursor-pointer rounded-md p-1 hover:bg-gray-100 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 focus:outline-none"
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
