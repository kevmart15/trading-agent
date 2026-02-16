<script lang="ts">
	import { onMount } from 'svelte';
	import { getWatchlist, addToWatchlist, removeFromWatchlist } from '$lib/services/api';
	import SafetyStatus from '$lib/components/SafetyStatus.svelte';

	let watchlist: any[] = [];
	let newSymbol = '';

	onMount(loadWatchlist);

	async function loadWatchlist() {
		try {
			watchlist = await getWatchlist();
		} catch {}
	}

	async function addSymbol() {
		const sym = newSymbol.trim().toUpperCase();
		if (!sym) return;
		try {
			await addToWatchlist(sym);
			newSymbol = '';
			await loadWatchlist();
		} catch {}
	}

	async function removeSymbol(symbol: string) {
		try {
			await removeFromWatchlist(symbol);
			await loadWatchlist();
		} catch {}
	}
</script>

<h2 class="text-xl font-bold mb-4">Settings</h2>

<div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
	<div class="bg-[#1e2130] rounded-lg p-4">
		<h3 class="text-sm font-semibold text-gray-400 uppercase mb-3">Watchlist</h3>
		<div class="flex gap-2 mb-4">
			<input
				type="text"
				bind:value={newSymbol}
				placeholder="Add symbol..."
				class="bg-[#0f1117] border border-gray-700 rounded px-3 py-1.5 text-sm flex-1 text-white"
				on:keydown={(e) => e.key === 'Enter' && addSymbol()}
			/>
			<button
				on:click={addSymbol}
				class="bg-blue-600 hover:bg-blue-700 text-white text-sm px-4 py-1.5 rounded transition-colors"
			>
				Add
			</button>
		</div>
		<div class="flex flex-wrap gap-2">
			{#each watchlist as item}
				<span class="bg-[#0f1117] border border-gray-700 rounded px-3 py-1 text-sm flex items-center gap-2">
					{item.symbol}
					<button
						on:click={() => removeSymbol(item.symbol)}
						class="text-gray-500 hover:text-red-400 text-xs"
					>x</button>
				</span>
			{/each}
		</div>
	</div>

	<SafetyStatus />
</div>
