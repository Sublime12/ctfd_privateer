<script lang="ts" setup>
import FileDropzone from '@/components/FileDropzone.vue';
import { computed, ref } from 'vue';

import {
  SelectItem,
  Select,
  SelectContent,
  SelectValue,
  SelectTrigger,
} from '@/components/ui/select';
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { useQuery, useMutation } from '@tanstack/vue-query';
import api from '@/core/api';
import { challenges } from '@/components/challenges/composables/challenges';
import { useRouter } from 'vue-router';
import { toast } from 'vue-sonner';

const files = ref<File[]>([]);
const selectedChallengeId = ref<string | null>(null);
const hostnameBase = ref('');
const internalPort = ref<string>('');

const formError = ref<string | null>(null);
const formSuccess = ref(false);

const chalsQuery = useQuery({
  queryKey: ['admin-challenge'],
  queryFn: challenges,
});

const canSubmit = computed(() => {
  if (files.value.length !== 1) return false;
  if (!selectedChallengeId.value) return false;
  if (!hostnameBase.value.trim()) return false;
  const port = parseInt(internalPort.value, 10);
  if (Number.isNaN(port) || port <= 0 || port > 65535) return false;
  return true;
});

const mode = ref<'global' | 'per_user'>('per_user');

const orchestrationMutation = useMutation({
  mutationFn: async () => {
    if (!canSubmit.value) {
      throw new Error('Formulaire incomplet');
    }

    const port = parseInt(internalPort.value, 10);
    const challengeId = selectedChallengeId.value;
    if (!challengeId) {
      throw new Error('Aucun challenge sélectionné');
    }

    const file = files.value[0];
    if (!file) {
      throw new Error('Aucun fichier sélectionné');
    }

    const formData = new FormData();
    formData.append('bundle', file);
    formData.append('internal_port', String(port));
    formData.append('hostname_base', hostnameBase.value.trim());
    formData.append('mode', mode.value);

    const res = await api.post(`/orchestrations/${challengeId}`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    return res.data;
  },
  onSuccess: () => {
    formSuccess.value = true;
    formError.value = null;
    files.value = [];
    internalPort.value = '';
  },
  onError: (err: any) => {
    formSuccess.value = false;
    formError.value = err?.response?.data?.detail ?? err?.message ?? 'Une erreur est survenue';
  },
});

const isSubmitting = computed(() => orchestrationMutation.isPending.value);

const router = useRouter();

async function handleSubmit() {
  formError.value = null;
  formSuccess.value = false;
  if (!canSubmit.value) return;
  await orchestrationMutation.mutateAsync();
  toast("Le build pour l'orchestration a bien été créé !");

  await router.push('/admin/orchestration');
}
</script>

<template>
  <div class="flex flex-col gap-6">
    <div>
      <RouterLink to="/admin/orchestration">
        <div class="mb-3 font-medium underline">Revenir en arrière</div>
      </RouterLink>
      <h1 class="text-xl leading-tight font-semibold">Uploader un <code>Dockerfile</code></h1>
      <p class="text-muted-foreground text-sm">Page pour uploader un fichier Dockerfile.</p>
    </div>
  </div>

  <div class="mt-8">
    <form class="space-y-6" @submit.prevent="handleSubmit">
      <FileDropzone
        v-model:modelValue="files"
        :maxSizeMb="5"
        :multiple="false"
        :accept="['.zip', '.tar.gz']"
      />

      <div class="grid gap-4 md:grid-cols-1">
        <div class="space-y-2">
          <Label for="challenge">Orchestration pour quel challenge ?</Label>
          <Select v-model="selectedChallengeId">
            <SelectTrigger id="challenge">
              <SelectValue placeholder="Sélectionne un challenge" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem
                v-for="challenge in chalsQuery.data.value || []"
                :key="challenge.id"
                :value="String(challenge.id)"
              >
                {{ challenge.name }}
              </SelectItem>
            </SelectContent>
          </Select>
        </div>

        <div class="space-y-2">
          <Label for="hostname-base">Sous domaine de base</Label>
          <div class="bg-background flex items-center rounded-md">
            <Input
              id="hostname-base"
              v-model="hostnameBase"
              placeholder="web-1"
              class="flex-1 rounded-r-none border-0 focus-visible:ring-0 focus-visible:ring-offset-0"
            />
            <span class="text-muted-foreground px-2 text-xs whitespace-nowrap">
              .chals.privateer.localhost
            </span>
          </div>
          <p class="text-muted-foreground text-xs">
            Ce préfixe sera combiné côté backend avec les IDs pour produire un hostname unique par
            instance.
          </p>
        </div>

        <div class="space-y-2">
          <Label for="internal-port">Port interne exposé par le service</Label>
          <Input
            id="internal-port"
            v-model="internalPort"
            type="number"
            min="1"
            max="65535"
            placeholder="Par exemple 80 ou 3000"
          />
        </div>
      </div>

      <div class="space-y-2">
        <Label>Type d'orchestration</Label>
        <Select v-model="mode">
          <SelectTrigger>
            <SelectValue placeholder="Sélectionne un type" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="per_user">Par personne</SelectItem>
            <SelectItem value="global">Globale</SelectItem>
          </SelectContent>
        </Select>
        <p class="text-muted-foreground text-xs">
          Globale: une instance partagée. Par personne: une instance par utilisateur.
        </p>
      </div>

      <div class="mt-16 flex items-center justify-end gap-3">
        <Button type="submit" :disabled="!canSubmit || isSubmitting">
          <span v-if="!isSubmitting">Créer un déploiement</span>
          <span v-else>Chargement...</span>
        </Button>
      </div>

      <p v-if="formError" class="text-destructive text-xs">
        {{ formError }}
      </p>
      <p v-else-if="formSuccess" class="text-xs text-emerald-600">Upload created successfully</p>
    </form>
  </div>
</template>
