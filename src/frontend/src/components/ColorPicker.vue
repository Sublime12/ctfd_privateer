<script setup lang="ts">
import { ref, onMounted } from 'vue';

const primaryColor = ref('#f97316');
const challengeColor = ref('#22c55e');

function applyPrimary(value: string) {
  primaryColor.value = value;
  document.body.style.setProperty('--primary', value);
  if (typeof window !== 'undefined') {
    window.localStorage.setItem('primaryColor', value);
  }
}

function applyChallenge(value: string) {
  challengeColor.value = value;
  document.body.style.setProperty('--color-challenge', value);
  if (typeof window !== 'undefined') {
    window.localStorage.setItem('challengeColor', value);
  }
}

onMounted(() => {
  if (typeof window === 'undefined') return;

  const rootStyle = getComputedStyle(document.body);

  const storedPrimary = window.localStorage.getItem('primaryColor');
  const storedChallenge = window.localStorage.getItem('challengeColor');

  const initialPrimary =
    storedPrimary || rootStyle.getPropertyValue('--primary').trim() || primaryColor.value;

  const initialChallenge =
    storedChallenge ||
    rootStyle.getPropertyValue('--color-challenge').trim() ||
    challengeColor.value;

  applyPrimary(initialPrimary);
  applyChallenge(initialChallenge);
});

function onPrimaryChange(event: Event) {
  const target = event.target as HTMLInputElement;
  applyPrimary(target.value);
}

function onChallengeChange(event: Event) {
  const target = event.target as HTMLInputElement;
  applyChallenge(target.value);
}
</script>

<template>
  <div class="space-y-4">
    <div class="flex items-center gap-3">
      <label class="text-sm font-medium">Couleur primaire</label>
      <input
        type="color"
        :value="primaryColor"
        @input="onPrimaryChange"
        class="border-border h-8 w-8 cursor-pointer rounded-full border bg-transparent p-0"
      />
      <span class="text-muted-foreground font-mono text-xs">
        {{ primaryColor }}
      </span>
    </div>

    <div class="flex items-center gap-3">
      <label class="text-sm font-medium">Couleur des challenges</label>
      <input
        type="color"
        :value="challengeColor"
        @input="onChallengeChange"
        class="border-border h-8 w-8 cursor-pointer rounded-full border bg-transparent p-0"
      />
      <span class="text-muted-foreground font-mono text-xs">
        {{ challengeColor }}
      </span>
    </div>
  </div>
</template>
