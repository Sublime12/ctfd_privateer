<script setup lang="ts">
withDefaults(
  defineProps<{
    /** Titre */
    title: string;
    /** Contenu */
    description: string;
    /** Image */
    image: string;
  }>(),
  {
    title: 'h1',
    description: 'some description',
  },
);
</script>

<template>
  <!-- Wrapper responsive -->
  <div class="bg-background w-full">
    <div
      class="mx-auto flex max-w-6xl flex-col items-center gap-10 px-4 py-12 md:flex-row md:items-start md:gap-20 md:px-8 md:py-12"
    >
      <!-- Texte -->
      <section class="flex-1 self-start">
        <h1 class="title-h1 mb-4">{{ title }}</h1>
        <p class="whitespace-pre-wrap text-gray-700">
          {{ description }}
        </p>
      </section>

      <!-- Image -->
      <section class="flex flex-1 justify-center md:justify-end">
        <img
          :src="image"
          alt="Information Image"
          class="h-max w-full max-w-md rounded-xl object-cover shadow-lg md:h-[500px]"
        />
      </section>
    </div>
  </div>
</template>

<style scoped></style>
