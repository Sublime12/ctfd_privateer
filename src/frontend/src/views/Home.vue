<script setup lang="ts">
import Footer from '@/components/Footer.vue';

</script>

<template>
    <div class="min-h-screen bg-cover bg-center bg-no-repeat home flex items-center justify-center">
        
        <div class="flex justify-center justify-items-center items-center ">
            <img src="../img/flag.png" alt="" class="">
            <h1 class="title-ctf text-white text-center self-end text-9xl -ml-30">CTF</h1>
        </div>
        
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
    background-color: rgba(0, 0, 0, 0.2); /* 20% black overlay */
    z-index: 0;
}

.home > *{
    position: relative;
    z-index: 1;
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