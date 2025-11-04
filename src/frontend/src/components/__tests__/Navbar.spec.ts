// src/components/__tests__/Navbar.spec.ts
import { describe, it, expect, vi } from 'vitest';
import { mount, RouterLinkStub } from '@vue/test-utils';
import { nextTick } from 'vue';
import Navbar from '@/components/Navbar.vue';
import { VueQueryPlugin, QueryClient } from '@tanstack/vue-query';

function makeQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: { retry: false, refetchOnWindowFocus: false },
      mutations: { retry: false },
    },
  });
}

function mountNavbar({ authed = false } = {}) {
  const queryClient = makeQueryClient();
  queryClient.setQueryData(['me'], authed ? { id: 1, username: 'alice' } : null);

  return mount(Navbar, {
    global: {
      plugins: [[VueQueryPlugin, { queryClient }]],
      stubs: { RouterLink: RouterLinkStub, RouterView: true },
    },
  });
}

describe('Navbar', () => {
  it('is closed by default (aria-label, classes, rotation)', () => {
    const wrapper = mountNavbar({ authed: false });

    const button = wrapper.get('button');
    const menu = wrapper.get('ul.navbar');
    const svg = wrapper.get('button svg');

    // open = false
    expect(button.attributes('aria-label')).toBe('close menu');
    expect(menu.classes()).toContain('opacity-0');
    expect(menu.classes()).toContain('invisible');
    expect(svg.classes()).toContain('rotate-0');
  });

  it('opens and updates aria-label on click', async () => {
    const wrapper = mountNavbar({ authed: false });

    const button = wrapper.get('button');
    const menu = wrapper.get('ul.navbar');
    const svg = wrapper.get('button svg');

    await button.trigger('click');
    await nextTick();

    expect(button.attributes('aria-label')).toBe('open menu');
    expect(menu.classes()).toContain('opacity-100');
    expect(menu.classes()).toContain('visible');
    expect(svg.classes()).toContain('-rotate-90');
  });
});
