<script setup lang="ts">
import FlagInput from '@/components/FlagInput.vue'
import { ref } from 'vue'
//-----Font Awesome -----//
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome'
import { library } from '@fortawesome/fontawesome-svg-core'
import { faTags, faXmark } from '@fortawesome/free-solid-svg-icons'
library.add(faTags, faXmark)

const { isOpen } = defineProps<{ isOpen: boolean }>()
const emit = defineEmits(['close'])


</script>

<template>
    <transition name="popup">
    <div v-if="isOpen" class="popup" @click.self="emit('close')">
        <div class="card" @click.stop>
            <div class="top-card flex justify-between items-center">
                <h2 class="text-2xl font-barlow">Challenge 1</h2>
                <div class="flex">
                    <button @click="emit('close')" class="cursor-pointer ml-auto shrink-0 p-2 text-gray-600 hover:text-blue-500 transition flex justify-center items-center w-auto h-auto">
                        <font-awesome-icon :icon="['fa','xmark']" class="text-2xl" />
                    </button>
                </div>
            </div>
            <div class="flex items-center gap-2 mt-1 mb-2">
                <font-awesome-icon :icon="['fas','tags']" class="text-xl shrink-0" />
                <div class="flex items-center gap-1 leading-none">
                <span>tag</span>
                <span class="opacity-60">-</span>
                <span>tag</span>
                <span class="opacity-60">-</span>
                <span>tag</span>
                </div>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-8 items-stretch">
                <!-- Colonne gauche -->
                <section>
                <p>
                    Duis magna ligula, posuere a suscipit vel, volutpat quis elit. Cras vel mi luctus, mollis orci ac, sagittis diam. Vivamus facilisis metus ac elementum egestas. Quisque sit amet sapien iaculis, lobortis urna in, porta tellus. Sed pulvinar mauris ac tempus lacinia. Praesent cursus tempus elit ac congue. Ut fermentum mauris sit amet risus vulputate, ac egestas urna vestibulum. In hac habitasse platea dictumst. Aliquam erat volutpat. Sed a blandit neque, in finibus ante.
                </p>
                </section>

                <!-- Colonne droite -->
                <section>
                <img src="../img/rectangle.png" alt="" class="w-full h-auto object-cover" />
                </section>
            </div>

            <!-- Bloc flag hors de la grille -->
            <div class="mt-8">
                <FlagInput/>
            </div>

            <!-- Boutons du bas (un à gauche, un à droite) -->
            <div class="mt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
                <div class="flex md:justify-start">
                <button class="btn-modification justify-self-start">Modifier</button>
                </div>
                <div class="flex md:justify-end">
                    <button class="btn-call-action">Ouvrir</button>
                </div>
            </div>
        </div>
    </div>
    </transition>
</template>

