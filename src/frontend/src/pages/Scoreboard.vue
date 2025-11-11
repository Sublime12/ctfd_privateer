<script setup lang="ts">
import scoreboardHeader from '@/assets/img/scoreboard_header.png';
import HeaderPage from '@/components/HeaderPage.vue';
</script>

<template>
  <HeaderPage
    :bg-src="scoreboardHeader"
    title="SCOREBOARD"
    height-class="h-[720px]"
    bg-fit="cover"
    :overlay="true"
    align="center"
  />
</template>

<style scoped></style>
