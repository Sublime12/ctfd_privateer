import './assets/main.css';

import { createApp } from 'vue';
import App from './App.vue';
import { router } from '@/router';
import { VueQueryPlugin, type VueQueryPluginOptions } from '@tanstack/vue-query';
import { createPinia } from 'pinia';
import { queryClient } from './core/auth';

const app = createApp(App);
const vueQueryPluginOptions: VueQueryPluginOptions = {
  queryClient: queryClient,
};
app.use(VueQueryPlugin, vueQueryPluginOptions);
app.use(createPinia());
app.use(router);
app.mount('#app');
