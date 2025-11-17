<script lang="ts" setup>
import { ref } from 'vue';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Separator } from '@/components/ui/separator';

const routingBackend = ref<'traefik' | 'kubernetes' | 'incus'>('traefik');

const setBackend = (value: 'traefik' | 'kubernetes' | 'incus') => {
  routingBackend.value = value;
};
</script>

<template>
  <div class="flex flex-col gap-6">
    <div>
      <h1 class="text-xl leading-tight font-semibold">Infra</h1>
      <p class="text-muted-foreground text-sm">
        High-level infrastructure configuration and routing backend.
      </p>
    </div>

    <Card>
      <CardHeader>
        <CardTitle class="text-sm">Routing backend</CardTitle>
        <CardDescription>Select how challenge instances are exposed.</CardDescription>
      </CardHeader>
      <CardContent class="space-y-4">
        <div class="flex flex-wrap gap-2">
          <Button
            size="sm"
            variant="outline"
            :class="routingBackend === 'traefik' && 'bg-muted'"
            @click="setBackend('traefik')"
          >
            Traefik
          </Button>
          <Button
            size="sm"
            variant="outline"
            :class="routingBackend === 'kubernetes' && 'bg-muted'"
            @click="setBackend('kubernetes')"
          >
            Kubernetes
          </Button>
          <Button
            size="sm"
            variant="outline"
            :class="routingBackend === 'incus' && 'bg-muted'"
            @click="setBackend('incus')"
          >
            Incus
          </Button>
        </div>

        <Separator />

        <p class="text-muted-foreground text-xs">
          Selected backend: <span class="font-medium">{{ routingBackend }}</span>
        </p>
      </CardContent>
    </Card>

    <Card>
      <CardHeader>
        <CardTitle class="text-sm">Danger zone</CardTitle>
        <CardDescription>Operations that affect running instances or images.</CardDescription>
      </CardHeader>
      <CardContent class="flex flex-wrap gap-3">
        <Button variant="destructive" size="sm"> Purge old instances </Button>
        <Button variant="destructive" size="sm"> Force rebuild all images </Button>
      </CardContent>
    </Card>
  </div>
</template>
