<script setup lang="ts"></script>

<template>
  <footer class="relative w-full bg-black text-white md:h-20 lg:h-20">
    <div
      class="relative mx-auto flex max-w-7xl flex-col items-center gap-4 px-4 py-6 sm:px-6 md:flex-row md:justify-center md:gap-0 lg:px-8"
    >
      <a href="#" class="cursor-pointer"
        ><img
          src="../img/logo_wht_bn.png"
          alt="Logo privateer"
          class="h-10 w-auto md:absolute md:top-1/2 md:left-6 md:h-14 md:-translate-y-1/2"
      /></a>

      <ul class="footer-btn flex flex-col items-center gap-4 md:flex-row md:gap-12">
        <li>
          <router-link
            :to="{ name: 'list-challenges' }"
            class="link-underline cursor-pointer uppercase"
          >
            Challenges
          </router-link>
        </li>
        <li>
          <router-link :to="{ name: 'scoreboard' }" class="link-underline cursor-pointer uppercase"
            >Scoreboard</router-link
          >
        </li>
        <li>
          <a href=""><button class="link-underline cursor-pointer">btn3</button></a>
        </li>
      </ul>
    </div>
  </footer>
</template>

<style scoped></style>
