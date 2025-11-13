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
import { useMe } from '@/core/auth';
import { watch } from 'vue';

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
      },
    });
  },
  { immediate: true },
);

const onSubmit = handleSubmit((values) => {
  console.log(values);
});
</script>

<template>
  <div>
    <h3 class="text-lg font-medium">Profil</h3>
    <p class="text-muted-foreground text-sm">Comment les autres te voient publiquement.</p>
  </div>
  <Separator />
  <form class="space-y-8" @submit="onSubmit">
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
      <Button type="submit">Modifier le profil</Button>
    </div>
  </form>
</template>
