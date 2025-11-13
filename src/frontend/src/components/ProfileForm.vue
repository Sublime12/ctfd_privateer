<script setup lang="ts">
import { toTypedSchema } from '@vee-validate/zod';
import { useForm } from 'vee-validate';
import * as z from 'zod';
import {
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from '@/components/ui/form';

import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Separator } from '@/components/ui/separator';
import { ErrorBody, profile, ProfilePayload, useMe } from '@/core/auth';
import { watch } from 'vue';
import { useMutation } from '@tanstack/vue-query';
import { AxiosError } from 'axios';
import { toast } from 'vue-sonner';

const { data: me } = useMe();

const profileFormSchema = toTypedSchema(
  z.object({
    username: z
      .string()
      .min(3, {
        message: 'Le username doit avoir au moins 3 caractères.',
      })
      .max(30, {
        message: 'Le username doit avoir au maximum 30 caractères.',
      }),
    affiliation: z.string().optional(),
  }),
);

const { handleSubmit, resetForm } = useForm({
  validationSchema: profileFormSchema,
  initialValues: {
    username: '',
    affiliation: '',
  },
});

watch(
  me,
  (val) => {
    if (!val) return;

    resetForm({
      values: {
        username: val.username ?? '',
        affiliation: val.affiliation ?? '',
      },
    });
  },
  { immediate: true },
);

const { mutateAsync, isPending, isError, error, reset } = useMutation<
  void,
  AxiosError<ErrorBody>,
  ProfilePayload
>({
  mutationFn: profile,
  onSuccess: async () => {
    toast(`Le profile a bien été modifié !`);
  },
});
const onSubmit = handleSubmit(async (values) => {
  await mutateAsync(values);
});
</script>

<template>
  <div>
    <h3 class="text-lg font-medium">Profil</h3>
    <p class="text-muted-foreground text-sm">Comment les autres te voient publiquement.</p>
  </div>
  <Separator />
  <form class="space-y-8" @submit="onSubmit">
    <p v-if="isError" class="mt-2 text-sm font-medium text-red-600" role="alert" aria-live="polite">
      {{ error?.response?.data.detail }}
    </p>
    <FormField v-slot="{ componentField }" name="username">
      <FormItem>
        <FormLabel>Username</FormLabel>
        <FormControl>
          <Input type="text" v-bind="componentField" />
        </FormControl>
        <FormDescription>
          C'est un pseudonym unique qui te différencie des autres utilisateurs.
        </FormDescription>
        <FormMessage />
      </FormItem>
    </FormField>

    <FormField v-slot="{ componentField }" name="affiliation">
      <FormItem>
        <FormLabel>Affiliation</FormLabel>
        <FormControl>
          <Input type="text" v-bind="componentField" />
        </FormControl>
        <FormMessage />
      </FormItem>
    </FormField>

    <div class="flex justify-start gap-2">
      <Button type="submit">
        <span v-if="isPending">Modification en cours...</span>
        <span v-else>Modifier le profil</span>
      </Button>
    </div>
  </form>
</template>
