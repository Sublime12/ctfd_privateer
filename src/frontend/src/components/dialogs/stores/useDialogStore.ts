import { defineStore } from 'pinia';
import { ref } from 'vue';
import type { Component } from 'vue';

type DialogPayload = {
  component: Component;
  props?: Record<string, unknown> | null;
  meta?: Record<string, unknown> | null;
};

type DialogState = {
  isOpen: boolean;
  payload: DialogPayload | null;
};

export const useDialogStore = defineStore('dialog', () => {
  const state = ref<DialogState>({
    isOpen: false,
    payload: null,
  });
  const pendingRefresh = ref(false);

  function show(
    component: Component,
    props?: Record<string, unknown>,
    meta?: Record<string, unknown>,
  ) {
    state.value.payload = { component, props: props ?? null, meta: meta ?? null };
    state.value.isOpen = true;
  }

  function close() {
    state.value.isOpen = false;
    state.value.payload = null;
  }

  function setPendingRefresh(v: boolean) {
    pendingRefresh.value = v;
  }

  function consumePendingRefresh() {
    const v = pendingRefresh.value;
    pendingRefresh.value = false;
    return v;
  }

  function toggle() {
    state.value.isOpen ? close() : (state.value.isOpen = true);
  }

  return {
    state,
    show,
    close,
    toggle,
    pendingRefresh,
    setPendingRefresh,
    consumePendingRefresh,
  };
});
