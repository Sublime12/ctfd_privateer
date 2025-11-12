<script setup lang="ts">
import parametresHeader from '@/assets/img/settings_header.jpeg';
import HeaderPage from '@/components/HeaderPage.vue';
</script>

<template>
  <HeaderPage
    :bg-src="parametresHeader"
    title="PARAMETRES"
    height-class="h-[720px]"
    bg-fit="cover"
    :overlay="true"
    align="center"
  />

  <h1>info</h1>
</template>
