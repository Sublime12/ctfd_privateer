<script setup lang="ts">
import { ref } from 'vue';
import { useMutation, useQueryClient } from '@tanstack/vue-query';
import type { AxiosError } from 'axios';
import { login, type LoginPayload, type ErrorBody, useMe, loginOnClient } from '@/core/auth';
import { router } from '@/router';

const username = ref('');
const password = ref('');

const client = useQueryClient();

const { isAuth } = useMe();

const { mutateAsync, isPending, isError, error, reset } = useMutation<
  void,
  AxiosError<ErrorBody>,
  LoginPayload
>({
  mutationFn: login,
  onSuccess: async (user) => {
    client.setQueryData(['me'], user);
    loginOnClient(user);
    await router.push('/challenges');
  },
});

async function onSubmit(e: Event) {
  e.preventDefault();
  reset();
  if (!username.value || !password.value) return;
  await mutateAsync({ username: username.value.trim(), password: password.value });
}
</script>

<template>
  {{ isAuth }}
  <div class="flex min-h-screen flex-1 items-center justify-center px-4 py-12 sm:px-6 lg:px-8">
    <div class="w-full max-w-sm space-y-10">
      <div>
        <h2 class="mt-10 text-center text-2xl font-bold tracking-tight text-zinc-950">Connexion</h2>
        <p class="text-center text-sm/6 text-zinc-500">
          Nouveau au CTF?
          {{ ' ' }}
          <a href="/auth/register" class="font-semibold text-blue-600 hover:text-blue-500"
            >S'inscrire</a
          >
        </p>
        <p
          v-if="isError"
          class="mt-2 text-center text-sm font-medium text-red-600"
          role="alert"
          aria-live="polite"
        >
          {{ error?.response?.data.detail }}
        </p>
      </div>
      <form class="space-y-6" @submit="onSubmit" novalidate>
        <div>
          <label for="email" class="block text-sm/6 font-medium text-zinc-800"
            >Nom d'utilisateur</label
          >
          <div class="mt-2">
            <input
              v-model="username"
              type="text"
              id="username"
              autocomplete="username"
              required
              :disabled="isPending"
              class="block w-full rounded-md bg-white px-3 py-1.5 text-base text-zinc-900 outline-1 -outline-offset-1 outline-zinc-300 placeholder:text-zinc-400 focus:outline-2 focus:-outline-offset-2 focus:outline-blue-600 disabled:opacity-60 sm:text-sm/6"
            />
          </div>
        </div>

        <div>
          <label for="password" class="block text-sm/6 font-medium text-zinc-800"
            >Mot de passe</label
          >
          <div class="mt-2">
            <input
              v-model="password"
              type="password"
              id="password"
              autocomplete="current-password"
              required
              :disabled="isPending"
              class="block w-full rounded-md bg-white px-3 py-1.5 text-base text-zinc-900 outline-1 -outline-offset-1 outline-zinc-300 placeholder:text-zinc-400 focus:outline-2 focus:-outline-offset-2 focus:outline-blue-600 disabled:opacity-60 sm:text-sm/6"
            />
          </div>
        </div>

        <div class="flex items-center justify-between">
          <div class="text-sm/6">
            <a href="/auth/forgot-password" class="font-semibold text-blue-600 hover:text-blue-500"
              >Mot de passe oublié?</a
            >
          </div>
        </div>

        <div>
          <button
            type="submit"
            :disabled="isPending"
            class="flex w-full justify-center rounded-md bg-blue-600 px-3 py-1.5 text-sm/6 font-semibold text-white shadow-xs hover:bg-blue-500 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 disabled:opacity-60"
          >
            <span v-if="isPending">Connexion...</span>
            <span v-else>Log in</span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>
