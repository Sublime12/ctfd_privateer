<script setup lang="ts">
import { useMutation, useQueryClient } from '@tanstack/vue-query';
import type { AxiosError } from 'axios';
import { ErrorBody, logout, logoutOnClient } from '@/core/auth';
import { router } from '@/router';
import { onMounted } from 'vue';

const client = useQueryClient();

const { mutateAsync } = useMutation<void, AxiosError<ErrorBody>, any>({
  mutationFn: logout,
  onSuccess: async () => {
    client.setQueryData(['me'], null);
    logoutOnClient();
    await router.push('/');
  },
});

onMounted(async () => {
  await mutateAsync({});
});
</script>

<template></template>
