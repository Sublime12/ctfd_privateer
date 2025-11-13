<script setup lang="ts">
import SidebarNav from '@/components/SidebarNav.vue';
</script>

<template>
  <div class="mx-auto max-w-7xl justify-center space-y-6 p-10 pb-16 md:block">
    <div class="block flex-col space-y-8 lg:flex lg:flex-row lg:space-y-0 lg:space-x-12">
      <aside class="lg:w-1/5">
        <SidebarNav />
      </aside>
      <div class="flex-1 lg:max-w-2xl">
        <div class="space-y-6">
          <slot />
        </div>
      </div>
    </div>
  </div>
</template>
