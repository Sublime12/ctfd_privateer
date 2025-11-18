<script setup lang="ts">
import { computed } from 'vue';

type Align = 'left' | 'center' | 'right';
type Fit = 'cover' | 'contain';

const props = withDefaults(
  defineProps<{
    /** Texte principal */
    title: string;
    /** Source de l'image de fond. */
    bgSrc: string;
    /** Hauteur Tailwind (ex: 'h-[720px]' | 'h-80' ) */
    heightClass?: string;
    /** Ajustement de l’image */
    bgFit?: Fit;
    /** Affiche un voile dégradé sombre par dessus l’image */
    overlay?: boolean;
    /** Alignement du contenu (texte) */
    align?: Align;
    /** Couleur du titre (utile si pas d’overlay) */
    titleClass?: string;
  }>(),
  {
    heightClass: 'h-[720px]',
    bgFit: 'contain',
    overlay: true,
    align: 'center',
    titleClass: 'text-white',
  },
);

const containerClasses = computed(() => {
  const justify =
    props.align === 'left'
      ? 'justify-start'
      : props.align === 'right'
        ? 'justify-end'
        : 'justify-center';

  return [
    'relative flex items-center',
    props.heightClass,
    justify,
    'bg-gray-200 bg-no-repeat bg-center',
    props.bgFit === 'cover' ? 'bg-cover' : 'bg-contain',
  ].join(' ');
});

const styleBg = computed(() => ({
  backgroundImage: `url(${props.bgSrc})`,
}));
</script>

<template>
  <section
    class="w-full overflow-hidden rounded-none"
    :class="containerClasses"
    :style="styleBg"
    role="img"
    :aria-label="title"
  >
    <!-- Overlay optionnel -->
    <div
      v-if="overlay"
      class="absolute inset-0 bg-black/70"
      style="opacity: 0.5"
      aria-hidden="true"
    />

    <!-- Bloc de contenu -->
    <div
      class="relative z-10 px-6 text-center"
      :class="{
        'text-left': align === 'left',
        'text-right': align === 'right',
      }"
    >
      <h1 class="font-barlow text-5xl font-bold sm:text-6xl" :class="titleClass">
        {{ title }}
      </h1>

      <!-- Slot: sous-titre / actions / breadcrumbs -->
      <div class="mt-4">
        <slot />
      </div>
    </div>
  </section>
</template>

<style scoped>
/* rien ici pour l'instant */
</style>
