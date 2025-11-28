import { onMounted, onBeforeUnmount, watch } from 'vue';
import { toast } from 'vue-sonner';
import { useQueryClient } from '@tanstack/vue-query';
import { useDialogStore } from '@/components/dialogs/stores/useDialogStore';

let socket: WebSocket | null = null;
let reconnectTimer = 0;

function wsUrl(): string {
  const loc = window.location;
  const protocol = loc.protocol === 'https:' ? 'wss:' : 'ws:';
  return `${protocol}//${loc.host}/api/notifications/ws`;
}

function handleMessage(
  ev: MessageEvent,
  queryClient: ReturnType<typeof useQueryClient>,
  dialog: ReturnType<typeof useDialogStore>,
) {
  try {
    const data = JSON.parse(ev.data);

    const handlers: Record<string, (d: any) => void> = {
      solve: (d) => {
        if (d.username && d.challenge_name) {
          toast(`${d.username} a résolu ${d.challenge_name}!`, { duration: 6000 });
        } else if (d.username) {
          toast(`${d.username} a résolu le challenge #${d.challenge_id}`, { duration: 6000 });
        } else {
          toast(`Quelqu'un a résolu le challenge #${d.challenge_id}`, { duration: 5000 });
        }
      },
      challenge_created: (d) => {
        toast(`Nouveau challenge ajouté : ${d.name}`, { duration: 5000 });
        if (dialog.state.isOpen && dialog.state.payload?.meta?.dialogType === 'challenge') {
          dialog.setPendingRefresh(true);
        } else {
          queryClient.invalidateQueries(['challenges']);
        }
      },
      challenge_revealed: (d) => {
        toast(`Un challenge a été révélé : ${d.name}`, { duration: 7000 });
        if (dialog.state.isOpen && dialog.state.payload?.meta?.dialogType === 'challenge') {
          dialog.setPendingRefresh(true);
        } else {
          queryClient.invalidateQueries(['challenges']);
        }
      },
    };

    try {
      const handler = handlers[data.type];
      if (typeof handler === 'function') {
        handler(data);
      } else {
        // Unknown event type — log for debugging but don't throw
        // eslint-disable-next-line no-console
        console.debug('Unknown notification type:', data.type, data);
      }
    } catch (err) {
      // Log handler runtime errors for developer visibility.
      // eslint-disable-next-line no-console
      console.error('Error handling notification:', err, data);
    }
  } catch (e) {
    // ignore invalid messages but surface in dev console
    // eslint-disable-next-line no-console
    console.debug('Received invalid notification payload', e);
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

  watch(
    () => dialog.state.isOpen,
    (isOpen) => {
      if (!isOpen && dialog.consumePendingRefresh()) {
        queryClient.invalidateQueries({ queryKey: ['challenges'] });
      }
    },
  );
}
