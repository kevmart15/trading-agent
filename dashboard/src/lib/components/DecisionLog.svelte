<script lang="ts">
	import { onMount } from 'svelte';
	import { getDecisions } from '$lib/services/api';
	import { latestDecision } from '$lib/services/websocket';
	import { formatDate } from '$lib/utils/format';

	export let limit = 10;
	let decisions: any[] = [];
	let expanded: Set<number> = new Set();

	latestDecision.subscribe((d) => {
		if (d) {
			decisions = [d, ...decisions].slice(0, 50);
		}
	});

	onMount(() => {
		loadDecisions();
		const interval = setInterval(loadDecisions, 30000);
		return () => clearInterval(interval);
	});

	async function loadDecisions() {
		try {
			decisions = await getDecisions(limit);
		} catch {}
	}

	function toggle(id: number) {
		if (expanded.has(id)) expanded.delete(id);
		else expanded.add(id);
		expanded = expanded;
	}

	function actionIcon(action: string) {
		switch (action) {
			case 'buy': return '&#9650;';
			case 'sell': return '&#9660;';
			case 'hold': return '&#8212;';
			case 'watch': return '&#128065;';
			default: return '?';
		}
	}

	function actionColor(action: string) {
		switch (action) {
			case 'buy': return 'text-emerald-400';
			case 'sell': return 'text-red-400';
			case 'hold': return 'text-gray-400';
			case 'watch': return 'text-yellow-400';
			default: return 'text-gray-400';
		}
	}
</script>

<div class="bg-[#1e2130] rounded-lg p-4">
	<h3 class="text-sm font-semibold text-gray-400 uppercase mb-3">AI Decisions</h3>
	{#if decisions.length === 0}
		<p class="text-gray-500 text-sm">No decisions yet</p>
	{:else}
		<div class="space-y-2 max-h-80 overflow-y-auto">
			{#each decisions as d, i}
				<div
					class="border border-gray-700/30 rounded p-2 hover:bg-white/5 cursor-pointer"
					on:click={() => toggle(i)}
				>
					<div class="flex items-center gap-2 text-sm">
						<span class="{actionColor(d.action)} text-lg">{@html actionIcon(d.action)}</span>
						<span class="font-medium">{d.symbol || '—'}</span>
						<span class="{actionColor(d.action)} uppercase font-bold text-xs">{d.action}</span>
						{#if d.confidence}
							<span class="text-gray-500 text-xs ml-auto">{(d.confidence * 100).toFixed(0)}% conf</span>
						{/if}
						<span class="text-gray-600 text-xs">{d.created_at ? formatDate(d.created_at) : ''}</span>
					</div>
					{#if expanded.has(i)}
						<p class="text-xs text-gray-400 mt-2 leading-relaxed">
							{d.reasoning || d.response_json || 'No reasoning provided'}
						</p>
					{/if}
				</div>
			{/each}
		</div>
	{/if}
</div>
