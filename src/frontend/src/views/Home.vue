<script setup lang="ts">
import Footer from '@/components/Footer.vue';

</script>

<template>
    <div class="min-h-screen bg-cover bg-center bg-no-repeat home flex items-center flex-col justify-center">
        
        <div class="side-line-left">
          <img class="brand-vertical" src="../img/logo_bn_wht_no_icon.png" alt="Privateer vertical logo" />
        </div>
        <div class="left-line"></div>
        <div class="side-line-right right-line"></div>


        <div class="flex justify-center justify-items-center items-center ">
            <img src="../img/flag.png" alt="" class="">
            <h1 class="title-ctf text-white text-center self-end text-9xl -ml-30">CTF</h1>
        </div>
        <h2 class="font-poppins text-4xl text-white font-extralight tracking-wide uppercase mt-10">Lorem ipsum dolor sit amet, consectetur adipiscing elit.</h2>
     </div>        

   
    <Footer></Footer>
</template>

<style scoped>

.home{

    background-image: url('../img/home_header.png');
    background-size: cover; 
    background-position: center; 
    height: 100vh;
}
.home::before{
    content: "";
    position: absolute;
    inset: 0;
    background-color: rgba(0, 0, 0, 0.2); 
    z-index: 0;
}

.home > *{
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
  content: "_";
  animation: blink 1s steps(1) infinite;
  margin-left: 2px;
}

@keyframes blink {
  0%, 50% {
    opacity: 1;
  }
  50.01%, 100% {
    opacity: 0;
  }
}

</style>