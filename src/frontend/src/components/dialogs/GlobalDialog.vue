<script setup lang="ts">
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore'
import { onMounted, onBeforeUnmount } from 'vue'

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
  <div
  >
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
      >
      </div>

      <!-- Dialog box -->
      <div
        class="relative z-10 w-full max-w-2xl mx-4 sm:mx-6 bg-white rounded-lg shadow-xl overflow-auto"
      >
        <!-- Close button -->
        <button
          @click="store.close()"
          class="absolute right-3 top-3 rounded-md p-1 hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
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