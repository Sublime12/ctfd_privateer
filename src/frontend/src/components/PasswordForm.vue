<script setup lang="ts">
import { toTypedSchema } from '@vee-validate/zod';
import { useForm } from 'vee-validate';
import * as z from 'zod';
import { FormControl, FormField, FormItem, FormLabel, FormMessage } from '@/components/ui/form';

import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Separator } from '@/components/ui/separator';
import { useMutation } from '@tanstack/vue-query';
import { AxiosError } from 'axios';
import { ChangePasswordPayload, ErrorBody, password, ProfilePayload } from '@/core/auth';
import { toast } from 'vue-sonner';

const profileFormSchema = toTypedSchema(
  z.object({
    current_password: z
      .string()
      .min(8, {
        message: 'Le mot de passe doit avoir au moins 8 caractères.',
      })
      .max(30, {
        message: 'Le mot de passe doit avoir au max 30 caractères.',
      }),
    new_password: z
      .string()
      .min(8, {
        message: 'Le mot de passe doit avoir au moins 8 caractères.',
      })
      .max(30, {
        message: 'Le mot de passe doit avoir au max 30 caractères.',
      }),
  }),
);

const { handleSubmit, resetForm } = useForm({
  validationSchema: profileFormSchema,
  initialValues: {},
});

const { mutateAsync, isPending, isError, error, reset } = useMutation<
  void,
  AxiosError<ErrorBody>,
  ChangePasswordPayload
>({
  mutationFn: password,
  onSuccess: async () => {
    toast(`Le mot de passe a bien été modifié !`);
  },
});
const onSubmit = handleSubmit(async (values) => {
  await mutateAsync(values);
  resetForm();
});
</script>

<template>
  <div>
    <h3 class="text-lg font-medium">Mot de passe</h3>
    <p class="text-muted-foreground text-sm">La configuration du mots de passe.</p>
  </div>
  <Separator />
  <form class="space-y-8" @submit="onSubmit">
    <p v-if="isError" class="mt-2 text-sm font-medium text-red-600" role="alert" aria-live="polite">
      {{ error?.response?.data.detail }}
    </p>
    <FormField v-slot="{ componentField }" name="current_password">
      <FormItem>
        <FormLabel>Mot de passe actuel</FormLabel>
        <FormControl>
          <Input type="password" v-bind="componentField" />
        </FormControl>
        <FormMessage />
      </FormItem>
    </FormField>

    <FormField v-slot="{ componentField }" name="new_password">
      <FormItem>
        <FormLabel>Nouveau mot de passe</FormLabel>
        <FormControl>
          <Input type="password" v-bind="componentField" />
        </FormControl>
        <FormMessage />
      </FormItem>
    </FormField>

    <div class="flex justify-start gap-2">
      <Button type="submit">
        <span v-if="isPending">Modification en cours...</span>
        <span v-else>Modifier le mot de passe</span>
      </Button>
    </div>
  </form>
</template>
