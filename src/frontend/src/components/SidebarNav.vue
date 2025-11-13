<script setup lang="ts">
import { RouterLink, useRoute } from 'vue-router';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/button';

interface Item {
  title: string;
  href: string;
}

const route = useRoute();

const sidebarNavItems: Item[] = [
  {
    title: 'Profile',
    href: '/settings/profile',
  },
  {
    title: 'Password',
    href: '/settings/password',
  },
];
</script>

<template>
  <nav class="block space-y-2 space-x-2 lg:flex lg:flex-col lg:space-y-1 lg:space-x-0">
    <Button
      v-for="item in sidebarNavItems"
      :key="item.title"
      :as="RouterLink"
      :to="item.href"
      variant="ghost"
      :class="
        cn(
          'w-full justify-start text-left',
          route.path === `${item.href}` && 'bg-muted hover:bg-muted',
        )
      "
    >
      {{ item.title }}
    </Button>
  </nav>
</template>
