<script setup lang="ts">
import { getSetup } from '@/core/auth';
import { useQuery } from '@tanstack/vue-query';
import InfoImage from '@/components/InfoImage.vue';

const { data } = useQuery({
  queryKey: ['setup'],
  queryFn: getSetup,
  retry: false,
});
</script>

<template>
  <div
    class="home flex min-h-screen flex-col items-center justify-center bg-cover bg-center bg-no-repeat"
  >
    <div class="side-line-left">
      <img
        class="brand-vertical"
        src="../assets/img/logo_bn_wht_no_icon.png"
        alt="Privateer vertical logo"
      />
    </div>
    <div class="left-line"></div>
    <div class="side-line-right right-line"></div>

    <div class="flex items-center justify-center justify-items-center">
      <img src="../assets/img/flag.png" alt="" class="" />
      <h1 class="title-ctf -ml-30 self-end text-center text-9xl text-white uppercase">
        {{ data?.settings?.name }}
      </h1>
    </div>
    <h2 class="font-poppins mt-10 text-4xl font-extralight tracking-wide text-white uppercase">
      {{ data?.settings?.slogan }}
    </h2>
  </div>

  <div class="bg-background w-full py-20">
    <div class="mx-auto max-w-7xl px-6">
      <InfoImage
        title="Informations"
        :description="data?.settings?.description || 'Découvrez Privateer et sa mission.'"
        image="/src/assets/img/info.jpeg"
      />
    </div>
  </div>
</template>

<style scoped>
.home {
  background-image:
    linear-gradient(rgba(0, 0, 0, 0.45), rgba(0, 0, 0, 0.45)), url('../assets/img/home_header.png');
  background-size: cover;
  background-position: center;
  height: 100vh;
}
.home::before {
  content: '';
  position: absolute;
  inset: 0;
  background-color: rgba(0, 0, 0, 0.2);
  z-index: 0;
}

.home > * {
  position: relative;
  z-index: 1;
}

.side-line-left {
  position: absolute;

  top: 2rem;
  left: 4.5rem;
  transform: translateX(-50%);
  z-index: 3;
  pointer-events: none;
}

.brand-vertical {
  display: block;

  height: clamp(72px, 18vh, 140px);
  width: auto;
}

.side-line-right {
  position: absolute;
  top: 10%;
  bottom: 5%;
  width: 2px;
  background-color: rgba(255, 255, 255, 0.7);
  z-index: 2;
  right: 4.5rem;
}

.left-line {
  position: absolute;
  top: 15%;
  bottom: 5%;
  left: 4.5rem;
  width: 2px;
  background-color: rgba(255, 255, 255, 0.7);
  z-index: 2;
}

.title-ctf::after {
  content: '_';
  animation: blink 1s steps(1) infinite;
  margin-left: 2px;
}

@keyframes blink {
  0%,
  50% {
    opacity: 1;
  }
  50.01%,
  100% {
    opacity: 0;
  }
}
</style>
