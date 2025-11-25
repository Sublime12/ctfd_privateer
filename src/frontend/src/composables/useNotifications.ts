import { onMounted, onBeforeUnmount, watch } from 'vue';
import { toast } from 'vue-sonner';
import { useQueryClient } from '@tanstack/vue-query';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';

let socket: WebSocket | null = null;
let reconnectTimer = 0;

function wsUrl(): string {
  const loc = window.location;
  const protocol = loc.protocol === 'https:' ? 'wss:' : 'ws:';
  // backend API root is mounted under /api
  return `${protocol}//${loc.host}/api/notifications/ws`;
}

function handleMessage(ev: MessageEvent, queryClient: ReturnType<typeof useQueryClient>, dialog: ReturnType<typeof useDialogStore>) {
  try {
    const data = JSON.parse(ev.data);
    switch (data.type) {
      case 'solve':
        if (data.username && data.challenge_name) {
          toast(`${data.username} a résolu ${data.challenge_name}!`, { duration: 6000 });
        } else if (data.username) {
          toast(`${data.username} a résolu le challenge #${data.challenge_id}`, { duration: 6000 });
        } else {
          toast(`Quelqu'un a résolu le challenge #${data.challenge_id}`, { duration: 5000 });
        }
        break;
      case 'challenge_created':
        toast(`Nouveau challenge ajouté : ${data.name}`, { duration: 5000 });
        // if a challenge modal is open, defer invalidation until it's closed
        if (dialog.state.isOpen && dialog.state.payload?.meta?.dialogType === 'challenge') {
          dialog.setPendingRefresh(true);
        } else {
          queryClient.invalidateQueries(['challenges']);
        }
        break;
      case 'challenge_revealed':
        toast(`Un challenge a été révélé : ${data.name}`, { duration: 7000 });
        if (dialog.state.isOpen && dialog.state.payload?.meta?.dialogType === 'challenge') {
          dialog.setPendingRefresh(true);
        } else {
          queryClient.invalidateQueries(['challenges']);
        }
        break;
      default:
        // ignore unknown events
        break;
    }
  } catch (e) {
    // ignore invalid messages
  }
}

function connect() {
  if (socket) return;

  socket = new WebSocket(wsUrl());

  socket.addEventListener('open', () => {
    reconnectTimer = 0;
  });


  socket.addEventListener('close', () => {
    socket = null;
    // simple reconnect with backoff
    reconnectTimer = Math.min(30000, reconnectTimer + 1000 || 1000);
    setTimeout(() => connect(), reconnectTimer);
  });

  socket.addEventListener('error', () => {
    socket?.close();
  });
}

function disconnect() {
  if (!socket) return;
  socket.close();
  socket = null;
}

export function useNotifications() {
  const queryClient = useQueryClient();
  const dialog = useDialogStore();

  const wrapped = (ev: MessageEvent) => handleMessage(ev, queryClient, dialog);

  onMounted(() => {
    connect();
    if (socket) socket.addEventListener('message', wrapped);
  });

  onBeforeUnmount(() => {
    if (socket) socket.removeEventListener('message', wrapped);
    disconnect();
  });

  // If a refresh was deferred while a challenge modal was open, apply it once the modal closes.
  watch(
    () => dialog.state.isOpen,
    (isOpen) => {
      if (!isOpen && dialog.consumePendingRefresh()) {
        queryClient.invalidateQueries({ queryKey: ['challenges'] });
      }
    },
  );
}
