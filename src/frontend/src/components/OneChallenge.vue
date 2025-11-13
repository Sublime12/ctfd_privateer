<script setup lang="ts">
import FlagInput from '@/components/FlagInput.vue';
//-----Font Awesome -----//
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome';
import { library } from '@fortawesome/fontawesome-svg-core';
import { faTags, faXmark } from '@fortawesome/free-solid-svg-icons';
library.add(faTags, faXmark);

import { computed } from 'vue';
import { useMe } from '@/core/auth';

const { isOpen } = defineProps<{ isOpen: boolean }>();
const emit = defineEmits(['close']);
const meQuery = useMe();
const isAdmin = computed(() => !!meQuery.data.value?.administrator);
</script>

<template>
  <transition name="popup">
    <div v-if="isOpen" class="popup" @click.self="emit('close')">
      <div class="card" @click.stop>
        <div class="top-card flex items-center justify-between">
          <h2 class="title-h2">Challenge 1</h2>
          <div class="flex">
            <button
              @click="emit('close')"
              class="ml-auto flex h-auto w-auto shrink-0 cursor-pointer items-center justify-center p-2 text-gray-600 transition hover:text-blue-500"
            >
              <font-awesome-icon :icon="['fa', 'xmark']" class="text-2xl" />
            </button>
          </div>
        </div>
        <div class="mt-1 mb-2 flex items-center gap-2">
          <font-awesome-icon :icon="['fas', 'tags']" class="shrink-0 text-xl" />
          <div class="flex items-center gap-1 leading-none">
            <span>tag</span>
            <span class="opacity-60">-</span>
            <span>tag</span>
            <span class="opacity-60">-</span>
            <span>tag</span>
          </div>
        </div>

        <div class="grid grid-cols-1 items-stretch gap-8 md:grid-cols-2">
          <!-- Colonne gauche -->
          <section>
            <p>
              Duis magna ligula, posuere a suscipit vel, volutpat quis elit. Cras vel mi luctus,
              mollis orci ac, sagittis diam. Vivamus facilisis metus ac elementum egestas. Quisque
              sit amet sapien iaculis, lobortis urna in, porta tellus. Sed pulvinar mauris ac tempus
              lacinia. Praesent cursus tempus elit ac congue. Ut fermentum mauris sit amet risus
              vulputate, ac egestas urna vestibulum. In hac habitasse platea dictumst. Aliquam erat
              volutpat. Sed a blandit neque, in finibus ante.
            </p>
          </section>

          <!-- Colonne droite -->
          <section>
            <img src="../img/rectangle.png" alt="" class="h-auto w-full object-cover" />
          </section>
        </div>

        <!-- Bloc flag hors de la grille -->
        <div class="mt-8">
          <FlagInput />
        </div>

        <!-- Boutons du bas (un à gauche, un à droite) -->
        <div class="mt-6 grid grid-cols-1 gap-6 md:grid-cols-2">
          <div class="flex md:justify-start">
            <button v-if="isAdmin" class="btn-modification justify-self-start">Modifier</button>
          </div>
          <div class="flex md:justify-end">
            <button class="btn-call-action">Ouvrir</button>
          </div>
        </div>
      </div>
    </div>
  </transition>
</template>
