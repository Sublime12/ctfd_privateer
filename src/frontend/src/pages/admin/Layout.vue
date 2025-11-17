<script lang="ts" setup>
import { computed } from 'vue';
import { Flag, GitBranch, Hammer, Home, ServerCog } from 'lucide-vue-next';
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

const { data: me } = useMe();
const route = useRoute();

const items = [
  {
    title: 'Dashboard',
    url: '/admin/dashboard',
    icon: Home,
  },
  {
    title: 'Challenges',
    url: '/admin/challenges',
    icon: Flag,
  },
  {
    title: 'Builds',
    url: '/admin/builds',
    icon: Hammer,
  },
  {
    title: 'Orchestration',
    url: '/admin/orchestration',
    icon: GitBranch,
  },
  {
    title: 'Infra',
    url: '/admin/infra',
    icon: ServerCog,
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
            <div class="grid flex-1 gap-1 py-4 text-left text-sm leading-tight">
              <span class="truncate font-semibold">
                {{ me?.username }}
              </span>
              <span class="text-muted-foreground truncate text-xs">
                {{ me?.affiliation || 'Administrator' }}
              </span>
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
              <SidebarMenuItem>
                <SidebarMenuButton as-child :class="cn('bottom-8 w-full justify-start text-left')">
                  <RouterLink to="/challenges" class="mt-auto flex h-full items-center gap-2">
                    <span>Retourner aux challenges</span>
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
        class="bg-background flex h-16 shrink-0 items-center justify-between gap-2 border-b px-4 transition-[width,height] ease-linear group-has-data-[collapsible=icon]/sidebar-wrapper:h-12"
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
