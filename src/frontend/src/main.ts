import './assets/main.css';

import { createApp } from 'vue';
import App from './App.vue';
import { router } from '@/router';
import { VueQueryPlugin } from '@tanstack/vue-query';
import { createPinia } from 'pinia';

const app = createApp(App);

document.body.style.setProperty("--color-challenge", "oklch(0.64 0.21 25)");
document.body.style.setProperty("--primary", "oklch(0.64 0.21 25)");
document.body.classList.add('dark')

app.use(createPinia());
app.use(router);
app.use(VueQueryPlugin);
app.mount('#app');
