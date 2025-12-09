<script setup lang="ts">
import { RouterLink, useRoute } from 'vue-router';
import { cn } from '@/lib/utils';
import { Button } from '@/components/ui/button';
import { getSetup } from '@/core/auth';
import { useQuery } from '@tanstack/vue-query';
import { ref, watch } from 'vue';

interface Item {
  title: string;
  href: string;
}

const route = useRoute();

const sidebarNavItems: Item[] = ref([
  {
    title: 'Profil',
    href: '/settings/profile',
  },
  {
    title: 'Authentification',
    href: '/settings/password',
  },
]);

const teamRoute = {
  title: 'Équipe',
  href: '/settings/team',
};

const { data } = useQuery({
  queryKey: ['setup'],
  queryFn: getSetup,
  retry: false,
});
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
    <Button
      v-if="data?.settings?.mode == 'team'"
      :as="RouterLink"
      :to="teamRoute.href"
      variant="ghost"
      :class="
        cn(
          'w-full justify-start text-left',
          route.path === `${teamRoute.href}` && 'bg-muted hover:bg-muted',
        )
      "
    >
      {{ teamRoute.title }}
    </Button>
  </nav>
</template>
