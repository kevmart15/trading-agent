const API_BASE = 'http://127.0.0.1:8000';

async function fetchJSON(path: string) {
	const res = await fetch(`${API_BASE}${path}`);
	if (!res.ok) throw new Error(`API error: ${res.status}`);
	return res.json();
}

export async function getAccount() {
	return fetchJSON('/api/account');
}

export async function getPositions() {
	return fetchJSON('/api/positions');
}

export async function getDecisions(limit = 50) {
	return fetchJSON(`/api/decisions?limit=${limit}`);
}

export async function getTrades(limit = 100) {
	return fetchJSON(`/api/trades?limit=${limit}`);
}

export async function getWatchlist() {
	return fetchJSON('/api/watchlist');
}

export async function getSafetyStatus() {
	return fetchJSON('/api/safety');
}

export async function addToWatchlist(symbol: string) {
	const res = await fetch(`${API_BASE}/api/watchlist/${symbol}`, { method: 'POST' });
	return res.json();
}

export async function removeFromWatchlist(symbol: string) {
	const res = await fetch(`${API_BASE}/api/watchlist/${symbol}`, { method: 'DELETE' });
	return res.json();
}
