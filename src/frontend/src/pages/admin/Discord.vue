<script lang="ts" setup>
import { ref, computed, watch } from 'vue';
import { useMutation, useQuery } from '@tanstack/vue-query';
import { Button } from '@/components/ui/button';
import { Label } from '@/components/ui/label';
import Input from '@/components/ui/input/Input.vue';
import api from '@/core/api';

type DiscordSettingResponse = {
  key: string;
  value: string;
};

type DiscordGetResponse = {
  url: string | null;
};

const discordUrl = ref('');

const formError = ref<string | null>(null);
const formSuccess = ref(false);

const { data, isLoading: isLoadingDiscord } = useQuery<DiscordGetResponse>({
  queryKey: ['discord-webhook'],
  queryFn: () => api.get('/discord').then((res) => res.data),
});

watch(
  () => data.value?.url,
  (val) => {
    if (val && !discordUrl.value) {
      discordUrl.value = val;
    }
  },
  { immediate: true },
);

const mutation = useMutation<DiscordSettingResponse, Error, string>({
  mutationFn: (url) => api.post('/discord', { url }).then((res) => res.data),
  onSuccess: () => {
    formSuccess.value = true;
    formError.value = null;
  },
  onError: (err: any) => {
    formSuccess.value = false;

    const detail = err?.response?.data?.detail;

    if (Array.isArray(detail) && detail.length > 0) {
      const first = detail[0];
      formError.value = first?.msg ?? 'Une erreur est survenue';
      return;
    }

    if (typeof detail === 'string') {
      formError.value = detail;
      return;
    }

    formError.value = err?.message ?? 'Une erreur est survenue';
  },
});

const loading = computed(() => mutation.isPending.value || isLoadingDiscord.value);
const disabled = computed(() => loading.value || !discordUrl.value);

function handleSubmit() {
  if (!discordUrl.value) return;
  mutation.reset();
  mutation.mutate(discordUrl.value);
}
</script>

<template>
  <form class="max-w-3xl space-y-6" @submit.prevent="handleSubmit">
    <div class="space-y-2">
      <Label>Discord webhook</Label>
      <Input class="mt-2" v-model="discordUrl" />
      <p class="text-muted-foreground text-xs">
        Le webhook discord représente un lien vers un channel spécifique.
      </p>

      <p v-if="formError" class="text-destructive text-xs">
        {{ formError }}
      </p>
      <p v-else-if="formSuccess" class="text-xs text-emerald-600">
        Webhook enregistré avec succès.
      </p>
    </div>

    <div class="mt-16 flex items-center justify-end gap-3">
      <Button type="submit" :disabled="disabled">
        <span v-if="!loading">Enregistrer</span>
        <span v-else>Chargement...</span>
      </Button>
    </div>
  </form>
</template>
