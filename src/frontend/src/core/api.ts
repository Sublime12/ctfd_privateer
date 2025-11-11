import axios from 'axios';

const api = axios.create({
  baseURL: ' https://privateer.localhost/api',
  headers: { 'Content-Type': 'application/json' },
});

export default api;
