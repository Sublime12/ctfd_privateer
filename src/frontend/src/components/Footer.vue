<script setup lang="ts">

</script>

<template>
  <footer class="w-full bg-black text-white relative lg:h-20 md:h-20">
    <div class="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 py-6 flex flex-col md:flex-row items-center md:justify-center gap-4 md:gap-0 relative">
      <a href="#" class="cursor-pointer"><img src="../img/logo_wht_bn.png" alt="Logo privateer" class="h-10 md:h-14 w-auto md:absolute md:left-6 md:top-1/2 md:-translate-y-1/2" /></a>

      <ul class="flex flex-col md:flex-row items-center gap-4 md:gap-12 footer-btn">
        <li>
            <router-link :to="{ name: 'list-challenges' }" class="uppercase link-underline cursor-pointer">
            btn1
            </router-link>
         </li>
        <li><a href=""><button class="link-underline cursor-pointer">btn2</button></a></li>
        <li><a href=""><button class="link-underline cursor-pointer">btn3</button></a></li>
      </ul>
    </div>
  </footer>
</template>

<style scoped>
</style>