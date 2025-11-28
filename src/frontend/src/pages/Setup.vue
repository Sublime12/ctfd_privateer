<script setup lang="ts">
import { toTypedSchema } from '@vee-validate/zod';
import { Check, Circle, Dot } from 'lucide-vue-next';
import { computed, ref, watch } from 'vue';
import * as z from 'zod';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Input } from '@/components/ui/input';
import {
  Select,
  SelectContent,
  SelectGroup,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';

import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from '@/components/ui/form';
import {
  Stepper,
  StepperDescription,
  StepperItem,
  StepperSeparator,
  StepperTitle,
  StepperTrigger,
} from '@/components/ui/stepper';
import { useMutation, useQuery } from '@tanstack/vue-query';
import { AxiosError } from 'axios';
import {
  ErrorBody,
  getSetup,
  loginOnClient,
  setup,
  setupOnClient,
  SetupPayload,
} from '@/core/auth';
import { useRouter } from 'vue-router';
import { toast } from 'vue-sonner';

const formSchema = [
  z.object({
    name: z.string(),
    slogan: z.string(),
    description: z.string(),
  }),
  z.object({
    username: z.string(),
    password: z.string().min(8).max(50),
  }),
  z.object({
    mode: z.union([z.literal('team'), z.literal('user')]),
  }),
];

const stepIndex = ref(1);
const steps = [
  {
    step: 1,
    title: 'Général',
    description: 'Les information générales du CTF',
  },
  {
    step: 2,
    title: 'Administration',
    description: 'Le compte administrateur par défaut',
  },
  {
    step: 3,
    title: 'Mode',
    description: 'Choisir le mode du CTF',
  },
];

async function onSubmit(values: SetupPayload) {
  await mutateAsync(values);
}

const query = useQuery({
  queryKey: ['setup'],
  queryFn: getSetup,
  retry: false,
});

const isSetup = computed(() => !!query.data.value?.is_setup);

watch(isSetup, async (newVal, _) => {
  if (newVal) {
    setupOnClient();
    await router.push('/challenges');
  }
});

const router = useRouter();

const { mutateAsync, isPending } = useMutation<void, AxiosError<ErrorBody>, SetupPayload>({
  mutationFn: setup,
  onSuccess: async () => {
    toast(`Le CTF a bien été créé !`, {
      description: 'Commencer votre CTF',
    });
    setupOnClient();
    loginOnClient();
    await router.push('/challenges');
  },
});
</script>

<template>
  <div class="bg-zinc-100 py-24 text-center text-4xl font-bold">
    <h1>Setup</h1>
  </div>
  <div class="mx-auto mt-16 max-w-7xl px-4 sm:px-6 lg:px-8">
    <div class="mx-auto max-w-3xl">
      <Form
        v-slot="{ meta, values, validate }"
        as=""
        keep-values
        :validation-schema="toTypedSchema(formSchema[stepIndex - 1])"
      >
        <Stepper
          v-slot="{ isNextDisabled, isPrevDisabled, nextStep, prevStep }"
          v-model="stepIndex"
          class="block w-full"
        >
          <form
            @keydown.enter.prevent="
              async (e) => {
                const target = e.target as HTMLElement;
                if (target.tagName === 'TEXTAREA' && e.shiftKey) {
                  return;
                }
                if (target.closest('[data-no-enter-submit]')) {
                  return;
                }

                await validate();

                if (stepIndex !== steps.length) {
                  if (meta.valid && !isNextDisabled) nextStep();
                } else if (meta.valid && !isPending) {
                  onSubmit(values);
                }
              }
            "
            @submit="
              (e) => {
                e.preventDefault();
                validate();

                if (stepIndex === steps.length && meta.valid) {
                  onSubmit(values);
                }
              }
            "
          >
            <div class="flex-start mb-16 flex w-full gap-2">
              <StepperItem
                v-for="step in steps"
                :key="step.step"
                v-slot="{ state }"
                class="relative flex w-full flex-col items-center justify-center"
                :step="step.step"
              >
                <StepperSeparator
                  v-if="step.step !== steps[steps.length - 1].step"
                  class="bg-muted group-data-[state=completed]:bg-primary absolute top-5 right-[calc(-50%+10px)] left-[calc(50%+20px)] block h-0.5 shrink-0 rounded-full"
                />

                <StepperTrigger as-child>
                  <Button
                    :variant="state === 'completed' || state === 'active' ? 'secondary' : 'outline'"
                    size="icon"
                    class="z-10 shrink-0 rounded-full"
                    :class="[
                      state === 'active' && 'ring-ring ring-offset-background ring-2 ring-offset-2',
                    ]"
                    :disabled="state !== 'completed' && !meta.valid"
                  >
                    <Check v-if="state === 'completed'" class="size-5" />
                    <Circle v-if="state === 'active'" />
                    <Dot v-if="state === 'inactive'" />
                  </Button>
                </StepperTrigger>

                <div class="mt-5 flex flex-col items-center text-center">
                  <StepperTitle class="text-sm font-semibold transition lg:text-base">
                    {{ step.title }}
                  </StepperTitle>
                  <StepperDescription
                    class="text-muted-foreground sr-only text-xs transition md:not-sr-only lg:text-sm"
                  >
                    {{ step.description }}
                  </StepperDescription>
                </div>
              </StepperItem>
            </div>

            <div class="mt-4 flex flex-col gap-4">
              <template v-if="stepIndex === 1">
                <FormField v-slot="{ componentField }" name="name">
                  <FormItem>
                    <FormLabel>Nom du CTF</FormLabel>
                    <FormControl>
                      <Input type="text" v-bind="componentField" />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                </FormField>

                <FormField v-slot="{ componentField }" name="slogan">
                  <FormItem>
                    <FormLabel>Slogan du CTF</FormLabel>
                    <FormControl>
                      <Input type="text" v-bind="componentField" />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                </FormField>

                <FormField v-slot="{ componentField }" name="description">
                  <FormItem>
                    <FormLabel>Description du CTF</FormLabel>
                    <FormControl>
                      <Textarea v-bind="componentField" />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                </FormField>
              </template>

              <template v-if="stepIndex === 2">
                <FormField v-slot="{ componentField }" name="username">
                  <FormItem>
                    <FormLabel>Username</FormLabel>
                    <FormControl>
                      <Input type="text" v-bind="componentField" />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                </FormField>

                <FormField v-slot="{ componentField }" name="password">
                  <FormItem>
                    <FormLabel>Mot de passe</FormLabel>
                    <FormControl>
                      <Input type="password" v-bind="componentField" />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                </FormField>
              </template>

              <template v-if="stepIndex === 3">
                <FormField v-slot="{ componentField }" name="mode">
                  <FormItem data-no-enter-submit>
                    <FormLabel>Mode du CTF</FormLabel>

                    <Select v-bind="componentField">
                      <FormControl>
                        <SelectTrigger class="w-full">
                          <SelectValue placeholder="Choisis le mode de CTF" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent>
                        <SelectGroup>
                          <SelectItem value="user"> Utilisateur </SelectItem>
                          <SelectItem value="team" disabled> Équipe </SelectItem>
                        </SelectGroup>
                      </SelectContent>
                    </Select>
                    <FormMessage />
                  </FormItem>
                </FormField>
              </template>
            </div>

            <div class="mt-8 flex items-center justify-between">
              <Button
                type="button"
                :disabled="isPrevDisabled"
                variant="outline"
                size="sm"
                @click="prevStep()"
              >
                Back
              </Button>
              <div class="flex items-center gap-3">
                <Button
                  v-if="stepIndex !== 3"
                  type="button"
                  :disabled="isNextDisabled"
                  size="sm"
                  @click="meta.valid && nextStep()"
                >
                  Next
                </Button>
                <Button
                  v-if="stepIndex === 3"
                  size="sm"
                  type="submit"
                  variant="default"
                  :disabled="isPending"
                >
                  <span v-if="isPending">En cours...</span>
                  <span v-else>Soumettre</span>
                </Button>
              </div>
            </div>
          </form>
        </Stepper>
      </Form>
    </div>
  </div>
</template>
