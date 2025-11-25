import { describe, it, expect, vi } from 'vitest';
import { mount } from '@vue/test-utils';
import { VueQueryPlugin, QueryClient } from '@tanstack/vue-query';
import { createPinia } from 'pinia';
import { ref } from 'vue';

let currentCheckFlag: any = null;

function makeQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: { retry: false, refetchOnWindowFocus: false },
      mutations: { retry: false },
    },
  });
}

async function mountCard({ challenge, me = null, checkFlag = null }: any) {
  const queryClient = makeQueryClient();
  queryClient.setQueryData(['me'], me);

  currentCheckFlag = checkFlag;

  vi.mock('@/components/challenges/composables/challenges', async (importOriginal) => {
    const actual = await importOriginal<any>();
    return {
      ...actual,
      useCheckChallengeSolvedQuery: () => ({ data: ref(currentCheckFlag) }),
    };
  });

  const { default: ChallengeCard } = await import('@/components/challenges/ChallengeCard.vue');

  return mount(ChallengeCard, {
    props: { challenge },
    global: {
      plugins: [[VueQueryPlugin, { queryClient }], createPinia()],
      stubs: {},
    },
  });
}

describe('ChallengeCard', () => {
  it('renders solved (green) when the user has a valid submission', async () => {
    const chal = {
      id: 42,
      name: 'Solved Chal',
      description: '',
      tags: ['pwn'],
      points: 100,
      flag: '',
      visible: true,
    };

    const wrapper = await mountCard({
      challenge: chal,
      me: { id: 1, username: 'alice' },
      checkFlag: { challenge_id: 42, flag: '', is_valid: true },
    });

    const outer = wrapper.get('div');
    expect(outer.attributes('class')).toContain('bg-green-600');
  });

  it('renders default blue when not solved', async () => {
    const chal = {
      id: 43,
      name: 'Unsolved Chal',
      description: '',
      tags: ['web'],
      points: 50,
      flag: '',
      visible: true,
    };

    const wrapper = await mountCard({
      challenge: chal,
      me: { id: 2, username: 'bob' },
      checkFlag: { challenge_id: 43, flag: '', is_valid: false },
    });

    const outer = wrapper.get('div');
    expect(outer.attributes('class')).toContain('bg-[#2E78A7]');
  });

  it('still shows solved color when challenge is hidden but user solved it', async () => {
    const chal = {
      id: 44,
      name: 'Hidden Solved',
      description: '',
      tags: ['misc'],
      points: 10,
      flag: '',
      visible: false,
    };

    const wrapper = await mountCard({
      challenge: chal,
      me: { id: 3, username: 'carol' },
      checkFlag: { challenge_id: 44, flag: '', is_valid: true },
    });

    const outer = wrapper.get('div');
    expect(outer.attributes('class')).toContain('bg-green-600');
  });
});
