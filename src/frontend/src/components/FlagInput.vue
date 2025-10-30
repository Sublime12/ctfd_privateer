<script setup lang="ts">
import { ref, watch } from 'vue'


</script>

<template>
  <form class="flex flex-col gap-3">
    <label for="flag" class="text-sm opacity-70">Entrez le flag</label>

    <!-- ligne input + bouton -->
    <div class="grid gap-4 grid-cols-1 md:grid-cols-2 items-center">
      <input
        id="flag"
        
        type="text"
        placeholder="ex: PRIVATEER{...}"
        class="w-full rounded-xl border border-gray-300/60 bg-white px-4 py-3 outline-none focus:ring-2 focus:ring-blue-100"
      />

      
      <button
        type="submit"
        class="btn-call-action w-full md:ml-auto"
        >
        Vérifier
      </button>
    </div>

  </form>
</template>