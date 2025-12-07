<script setup lang="ts">
import FormLayout from '@/layouts/FormLayout.vue';
import TeamForm from '@/components/TeamForm.vue';
</script>

<template>
  <div class="bg-muted py-24 text-center text-4xl font-bold">
    <h1>Paramètres</h1>
  </div>
  <FormLayout>
    <TeamForm />
  </FormLayout>
</template>
