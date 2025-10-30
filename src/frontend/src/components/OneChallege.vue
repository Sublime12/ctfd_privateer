<script setup lang="ts">
import { FontAwesomeIcon } from '@fortawesome/vue-fontawesome'
import { library } from '@fortawesome/fontawesome-svg-core'
import { faTag } from '@fortawesome/free-solid-svg-icons'
library.add(faTag)
</script>

<template>
  <div class="popup">
    <div class="card">
        <h2 class="text-2xl font-barlow ">Challenge 1</h2>
        <ul class="flex flex-row">
            <li> <font-awesome-icon :icon="['fas','tag']"  /></li>
            <li>tag</li>
            <li>tag</li>
            <li>tag</li>
        </ul>
        
        <div class="grid grid-cols-1 md:grid-cols-2 gap-8 items-end">
        <section>
            <p>
                Duis magna ligula, posuere a suscipit vel, volutpat quis elit. Cras vel mi luctus, mollis orci ac, sagittis diam. Vivamus facilisis metus ac elementum egestas. Quisque sit amet sapien iaculis, lobortis urna in, porta tellus. Sed pulvinar mauris ac tempus lacinia. Praesent cursus tempus elit ac congue. Ut fermentum mauris sit amet risus vulputate, ac egestas urna vestibulum. In hac habitasse platea dictumst. Aliquam erat volutpat. Sed a blandit neque, in finibus ante.
            </p>
            <button class="btn-modification">
                modifier
            </button>
        </section>
        <section>
            <img src="../img/rectangle.png" alt="">
            <button class="btn-call-action">
                ouvrir
            </button>

        </section>
        </div>
    </div>
  </div>
</template>

<style>
</style>