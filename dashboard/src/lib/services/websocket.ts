import { writable } from 'svelte/store';

const WS_URL = 'ws://127.0.0.1:8000/ws';

export const wsConnected = writable(false);
export const latestBar = writable<any>(null);
export const latestDecision = writable<any>(null);
export const latestTrade = writable<any>(null);

let ws: WebSocket | null = null;
let reconnectTimer: ReturnType<typeof setTimeout>;

export function connectWebSocket() {
	if (ws && ws.readyState === WebSocket.OPEN) return;

	ws = new WebSocket(WS_URL);

	ws.onopen = () => {
		wsConnected.set(true);
		console.log('WebSocket connected');
	};

	ws.onmessage = (event) => {
		try {
			const msg = JSON.parse(event.data);
			switch (msg.type) {
				case 'bar':
					latestBar.set(msg.data);
					break;
				case 'decision':
					latestDecision.set(msg.data);
					break;
				case 'trade':
					latestTrade.set(msg.data);
					break;
			}
		} catch (e) {
			console.error('WebSocket parse error:', e);
		}
	};

	ws.onclose = () => {
		wsConnected.set(false);
		console.log('WebSocket disconnected, reconnecting in 3s...');
		reconnectTimer = setTimeout(connectWebSocket, 3000);
	};

	ws.onerror = () => {
		ws?.close();
	};
}

export function disconnectWebSocket() {
	clearTimeout(reconnectTimer);
	ws?.close();
	ws = null;
}
