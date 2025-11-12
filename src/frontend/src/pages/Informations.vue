<script setup lang="ts">
import informationsHeader from '@/assets/img/info_header.jpeg';
import HeaderPage from '@/components/HeaderPage.vue';
</script>

<template>
  <HeaderPage
    :bg-src="informationsHeader"
    title="INFORMATIONS"
    height-class="h-[720px]"
    bg-fit="cover"
    :overlay="true"
    align="center"
  />

  <h1>info</h1>
</template>
