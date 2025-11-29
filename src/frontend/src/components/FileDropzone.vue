<script setup lang="ts">
import { ref, computed } from 'vue';
import { useDropZone } from '@vueuse/core';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/card';
import { cn } from '@/lib/utils';

const props = withDefaults(
  defineProps<{
    modelValue?: File[];
    accept?: string | string[];
    multiple?: boolean;
    maxSizeMb?: number;
  }>(),
  {
    modelValue: () => [],
    multiple: true,
    maxSizeMb: 10,
  },
);

const emit = defineEmits<{
  (e: 'update:modelValue', value: File[]): void;
}>();

const dropZoneRef = ref<HTMLElement | null>(null);
const inputRef = ref<HTMLInputElement | null>(null);
const files = ref<File[]>([...props.modelValue]);
const isDragging = ref(false);

function normalizedAccept() {
  if (!props.accept) return undefined;
  return Array.isArray(props.accept) ? props.accept : [props.accept];
}

function isAcceptedType(file: File, type: string) {
  if (type.startsWith('.')) {
    return file.name.toLowerCase().endsWith(type.toLowerCase());
  }
  if (type.endsWith('/*')) {
    const base = type.slice(0, -2);
    return file.type.startsWith(base);
  }
  return file.type === type;
}

function addFiles(newFiles: File[]) {
  const accepted = normalizedAccept();
  const maxBytes = (props.maxSizeMb ?? 10) * 1024 * 1024;
  let next: File[] = props.multiple ? [...files.value] : [];

  for (const file of newFiles) {
    if (accepted && !accepted.some((type) => isAcceptedType(file, type))) continue;
    if (file.size > maxBytes) continue;
    if (!props.multiple && next.length >= 1) break;
    next.push(file);
  }

  files.value = next;
  emit('update:modelValue', next);
}

function handleFileInputChange(event: Event) {
  const target = event.target as HTMLInputElement;
  if (!target.files?.length) return;
  addFiles(Array.from(target.files));
  target.value = '';
}

const { isOverDropZone } = useDropZone(dropZoneRef, {
  onDrop: (droppedFiles) => {
    if (!droppedFiles) return;
    addFiles(droppedFiles);
  },
});

const borderClass = computed(() =>
  isOverDropZone.value || isDragging.value
    ? 'border-primary bg-muted/60'
    : 'border-dashed border-muted-foreground/30 bg-background',
);

const hasFiles = computed(() => files.value.length > 0);

function openFileDialog() {
  inputRef.value?.click();
}

function formatFileSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(2)} MB`;
}
</script>

<template>
  <Card
    ref="dropZoneRef"
    :class="
      cn(
        'w-full cursor-pointer rounded-lg border px-4 py-6 text-center transition-colors',
        borderClass,
      )
    "
    @click="openFileDialog"
    @dragenter.prevent="isDragging = true"
    @dragleave.prevent="isDragging = false"
    @dragend.prevent="isDragging = false"
  >
    <CardHeader class="space-y-1">
      <CardTitle class="text-sm font-medium">
        Drop des fichiers ici ou click pour uploader
      </CardTitle>
      <CardDescription class="text-xs">
        {{ props.multiple ? 'Tu peux upload plusieurs fichiers.' : 'Juste un fichier' }}
        Max {{ props.maxSizeMb }} Go
      </CardDescription>
    </CardHeader>

    <CardContent class="space-y-3">
      <input
        ref="inputRef"
        type="file"
        class="hidden"
        :multiple="props.multiple"
        :accept="Array.isArray(props.accept) ? props.accept.join(',') : props.accept"
        @change="handleFileInputChange"
      />

      <div
        class="border-muted-foreground/30 bg-muted/40 text-muted-foreground flex min-h-14 items-center justify-center rounded-md border border-dashed text-xs"
        v-if="!hasFiles"
      >
        No files selected yet.
      </div>

      <ul v-else class="space-y-1 text-left text-sm">
        <li
          v-for="file in files"
          :key="file.name + '-' + file.lastModified"
          class="flex items-center justify-between rounded-md border bg-blue-50/50 px-2 py-1"
        >
          <span class="max-w-[70%] truncate">{{ file.name }}</span>
          <span class="text-muted-foreground ml-2 text-xs">
            {{ formatFileSize(file.size) }}
          </span>
        </li>
      </ul>
    </CardContent>
  </Card>
</template>
