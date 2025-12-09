import './assets/main.css';

import { createApp } from 'vue';
import App from './App.vue';
import { router } from '@/router';
import { VueQueryPlugin } from '@tanstack/vue-query';
import { createPinia } from 'pinia';

const app = createApp(App);

app.use(createPinia());
app.use(router);
app.use(VueQueryPlugin);
app.mount('#app');
