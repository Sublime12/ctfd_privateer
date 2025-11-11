<script setup lang="ts">
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from '@/components/ui/card';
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
  <div class="home flex min-h-screen flex-1 items-center justify-center px-4 py-12 sm:px-6 lg:px-8">
    <div class="w-full max-w-sm space-y-10 rounded-2xl bg-white px-10 py-10">
      <div>
        <h2 class="text-center text-2xl font-bold tracking-tight">Connexion</h2>
        <p class="text-center text-sm/6">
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
              class="block w-full rounded-md bg-zinc-50 px-3 py-1.5 text-base outline-1 -outline-offset-1 outline-zinc-300 placeholder:text-zinc-400 focus:outline-2 focus:-outline-offset-2 focus:outline-blue-600 disabled:opacity-60 sm:text-sm/6"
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
              class="block w-full rounded-md bg-zinc-50 px-3 py-1.5 text-base outline-1 -outline-offset-1 outline-zinc-300 placeholder:text-zinc-400 focus:outline-2 focus:-outline-offset-2 focus:outline-blue-600 disabled:opacity-60 sm:text-sm/6"
            />
          </div>
        </div>

        <div>
          <button
            type="submit"
            :disabled="isPending"
            class="flex w-full justify-center rounded-md bg-blue-600 px-3 py-1.5 text-sm/6 font-semibold text-zinc-50 shadow-xs hover:bg-blue-500 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600 disabled:opacity-60"
          >
            <span v-if="isPending">Connexion...</span>
            <span v-else>Log in</span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.home {
  background-image:
    linear-gradient(rgba(0, 0, 0, 0.65), rgba(0, 0, 0, 0.65)),
    url('../../assets/img/home_header.png');
  background-size: cover;
  background-position: center;
  height: 100vh;
}
.home::before {
  content: '';
  position: absolute;
  inset: 0;
  background-color: rgba(0, 0, 0, 0.2);
  z-index: 0;
}

.home > * {
  position: relative;
  z-index: 1;
}

.side-line-left {
  position: absolute;

  top: 2rem;
  left: 4.5rem;
  transform: translateX(-50%);
  z-index: 3;
  pointer-events: none;
}

.brand-vertical {
  display: block;

  height: clamp(72px, 18vh, 140px);
  width: auto;
}

.side-line-right {
  position: absolute;
  top: 10%;
  bottom: 5%;
  width: 2px;
  background-color: rgba(255, 255, 255, 0.7);
  z-index: 2;
  right: 4.5rem;
}

.left-line {
  position: absolute;
  top: 15%;
  bottom: 5%;
  left: 4.5rem;
  width: 2px;
  background-color: rgba(255, 255, 255, 0.7);
  z-index: 2;
}

.title-ctf::after {
  content: '_';
  animation: blink 1s steps(1) infinite;
  margin-left: 2px;
}

@keyframes blink {
  0%,
  50% {
    opacity: 1;
  }
  50.01%,
  100% {
    opacity: 0;
  }
}
</style>
