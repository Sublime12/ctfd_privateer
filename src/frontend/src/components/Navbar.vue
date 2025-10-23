<script setup lang="ts">
import { ref } from 'vue'

type NavItem = {
  label: string
  to: string
  external?: boolean
}

const props = defineProps<{
  brand?: string
  nav?: NavItem[]
}>()

const isOpen = ref(false)
const toggle = () => (isOpen.value = !isOpen.value)
</script>

<template>
  <nav class="w-full border-b bg-white/80 backdrop-blur supports-[backdrop-filter]:bg-white/60">
    <div class="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
      <div class="flex h-16 items-center justify-between">
        <a class="flex items-center gap-2 font-semibold text-gray-900 hover:opacity-90" href="/">
          <span class="inline-block h-7 w-7 rounded bg-blue-600"></span>
          <span class="text-lg">{{ props.brand ?? 'Privateer' }}</span>
        </a>

        <!-- Desktop nav -->
        <ul class="hidden items-center gap-6 md:flex">
          <li v-for="(item, i) in props.nav" :key="i">
            <a
              v-if="!item.external"
              :href="item.to"
              class="text-sm font-medium text-gray-700 hover:text-gray-900"
            >
              {{ item.label }}
            </a>
            <a
              v-else
              :href="item.to"
              target="_blank"
              rel="noopener noreferrer"
              class="inline-flex items-center gap-1 text-sm font-medium text-gray-700 hover:text-gray-900"
              title="Open in new tab"
            >
              {{ item.label }}
              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" class="h-3.5 w-3.5 fill-current">
                <path d="M11 3h6v6h-2V6.41l-6.29 6.3-1.42-1.42L13.59 5H11V3Z" />
                <path d="M5 5h4v2H7v6h6v-2h2v4H5V5Z" />
              </svg>
            </a>
          </li>
        </ul>

        <div class="hidden md:flex">
          <a
            href="#"
            class="rounded-lg border border-transparent bg-blue-600 px-3.5 py-2 text-sm font-semibold text-white shadow hover:bg-blue-700"
          >
            Sign in
          </a>
        </div>

        <button
          class="inline-flex items-center justify-center rounded-lg p-2 md:hidden"
          :aria-expanded="isOpen"
          aria-controls="mobile-nav"
          @click="toggle"
        >
          <span class="sr-only">Open main menu</span>
          <svg v-if="!isOpen" xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" viewBox="0 0 20 20" fill="currentColor">
            <path d="M3 6h14M3 10h14M3 14h14"/>
          </svg>
          <svg v-else xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" viewBox="0 0 20 20" fill="currentColor">
            <path d="M4.222 4.222 15.778 15.78M15.778 4.222 4.222 15.78"/>
          </svg>
        </button>
      </div>
    </div>

    <div
      id="mobile-nav"
      class="md:hidden"
      v-show="isOpen"
    >
      <ul class="space-y-1 border-t px-4 py-3">
        <li v-for="(item, i) in props.nav" :key="i">
          <a
            v-if="!item.external"
            :href="item.to"
            class="block rounded-md px-3 py-2 text-base font-medium text-gray-700 hover:bg-gray-100"
            @click="isOpen=false"
          >
            {{ item.label }}
          </a>
          <a
            v-else
            :href="item.to"
            target="_blank"
            rel="noopener noreferrer"
            class="block rounded-md px-3 py-2 text-base font-medium text-gray-700 hover:bg-gray-100"
            @click="isOpen=false"
          >
            {{ item.label }}
          </a>
        </li>
        <li class="pt-1">
          <a
            href="#"
            class="block rounded-lg border border-transparent bg-blue-600 px-3 py-2 text-base font-semibold text-white text-center hover:bg-blue-700"
            @click="isOpen=false"
          >
            Sign in
          </a>
        </li>
      </ul>
    </div>
  </nav>
</template>