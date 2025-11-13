<script setup lang="ts">
import { toTypedSchema } from '@vee-validate/zod';
import { useForm } from 'vee-validate';
import * as z from 'zod';
import { FormControl, FormField, FormItem, FormLabel, FormMessage } from '@/components/ui/form';

import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Separator } from '@/components/ui/separator';

const profileFormSchema = toTypedSchema(
  z.object({
    username: z
      .string()
      .min(2, {
        message: 'Username must be at least 2 characters.',
      })
      .max(30, {
        message: 'Username must not be longer than 30 characters.',
      }),
    email: z
      .string({
        required_error: 'Please select an email to display.',
      })
      .email(),
    bio: z
      .string()
      .max(160, { message: 'Bio must not be longer than 160 characters.' })
      .min(4, { message: 'Bio must be at least 2 characters.' }),
    urls: z
      .array(
        z.object({
          value: z.string().url({ message: 'Please enter a valid URL.' }),
        }),
      )
      .optional(),
  }),
);

const { handleSubmit, resetForm } = useForm({
  validationSchema: profileFormSchema,
  initialValues: {
    bio: 'I own a computer.',
    urls: [{ value: 'https://shadcn.com' }, { value: 'http://twitter.com/shadcn' }],
  },
});

const onSubmit = handleSubmit((values) => {
  console.log(values);
});
</script>

<template>
  <div>
    <h3 class="text-lg font-medium">Mot de passe</h3>
    <p class="text-muted-foreground text-sm">La configuration du mots de passe.</p>
  </div>
  <Separator />
  <form class="space-y-8" @submit="onSubmit">
    <FormField v-slot="{ componentField }" name="currentPassword">
      <FormItem>
        <FormLabel>Mot de passe actuel</FormLabel>
        <FormControl>
          <Input type="password" v-bind="componentField" />
        </FormControl>
        <FormMessage />
      </FormItem>
    </FormField>

    <FormField v-slot="{ componentField }" name="newPassword">
      <FormItem>
        <FormLabel>Nouveau mot de passe</FormLabel>
        <FormControl>
          <Input type="password" v-bind="componentField" />
        </FormControl>
        <FormMessage />
      </FormItem>
    </FormField>

    <div class="flex justify-start gap-2">
      <Button type="submit"> Modifier le mot de passe </Button>
    </div>
  </form>
</template>
