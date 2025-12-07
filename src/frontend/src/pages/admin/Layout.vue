<script lang="ts" setup>
import { computed } from 'vue';
import {
  CatIcon,
  ChartLineIcon,
  Flag,
  GitBranch,
  Hammer,
  Home,
  LayoutTemplateIcon,
  ServerCog,
} from 'lucide-vue-next';
import { cn } from '@/lib/utils';
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarInset,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  SidebarProvider,
  SidebarRail,
  SidebarTrigger,
} from '@/components/ui/sidebar';
import { useMe } from '@/core/auth';
import { useRoute, RouterLink, RouterView } from 'vue-router';
import { faDiscord } from '@fortawesome/free-brands-svg-icons';

const { data: me } = useMe();
const route = useRoute();

const items = [
  {
    title: 'Dashboard',
    url: '/admin/dashboard',
    icon: Home,
  },
  {
    title: 'Orchestration',
    url: '/admin/orchestration',
    icon: GitBranch,
  },
  {
    title: 'Thème',
    url: '/admin/theme',
    icon: LayoutTemplateIcon,
  },
  {
    title: 'Discord',
    url: '/admin/discord',
    icon: CatIcon,
  },
];

const currentSectionTitle = computed(
  () => items.find((item) => route.path.startsWith(item.url))?.title ?? 'Admin',
);
</script>

<template>
  <SidebarProvider>
    <Sidebar>
      <SidebarHeader>
        <SidebarMenu>
          <SidebarMenuItem>
            <div class="flex flex-1 gap-1 py-4 text-left text-sm leading-tight">
              <div
                class="bg-sidebar-primary text-sidebar-primary-foreground flex aspect-square size-8 items-center justify-center rounded-lg"
              >
                <img
                  class="rounded"
                  :src="`https://ui-avatars.com/api/?name=${me?.username}`"
                  :alt="me?.username"
                />
              </div>
              <div class="ml-2 flex flex-col">
                <span class="truncate font-semibold">
                  {{ me?.username }}
                </span>
                <span class="text-muted-foreground truncate text-xs">
                  {{ me?.affiliation || 'Administrator' }}
                </span>
              </div>
            </div>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarHeader>
      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupLabel>Administration</SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              <SidebarMenuItem v-for="item in items" :key="item.title">
                <SidebarMenuButton
                  as-child
                  :class="
                    cn(
                      'w-full justify-start text-left',
                      route.path.startsWith(item.url) && 'bg-muted hover:bg-muted',
                    )
                  "
                >
                  <RouterLink :to="item.url" class="flex items-center gap-2">
                    <component :is="item.icon" class="h-4 w-4" />
                    <span>{{ item.title }}</span>
                  </RouterLink>
                </SidebarMenuButton>
              </SidebarMenuItem>
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>
      <SidebarFooter />
      <SidebarRail />
    </Sidebar>

    <SidebarInset>
      <header
        class="bg-background flex h-20 shrink-0 items-center justify-between gap-2 border-b px-4 transition-[width,height] ease-linear group-has-data-[collapsible=icon]/sidebar-wrapper:h-12"
      >
        <div class="flex items-center gap-2">
          <SidebarTrigger class="-ml-1" />
          <span class="text-muted-foreground text-sm font-semibold">
            {{ currentSectionTitle }}
          </span>
        </div>
      </header>

      <main class="flex flex-1 flex-col gap-4 p-4 pt-3">
        <RouterView />
      </main>
    </SidebarInset>
  </SidebarProvider>
</template>
