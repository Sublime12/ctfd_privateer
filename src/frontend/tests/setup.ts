import { afterEach } from 'vitest';
import { cleanup, configure } from '@testing-library/vue';
import { config } from '@vue/test-utils';
import { VueQueryPlugin, QueryClient } from '@tanstack/vue-query';

afterEach(() => cleanup());

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { retry: false, refetchOnWindowFocus: false },
    mutations: { retry: false },
  },
});

config.global.plugins = config.global.plugins || [];
config.global.plugins.push([VueQueryPlugin, { queryClient }]);
