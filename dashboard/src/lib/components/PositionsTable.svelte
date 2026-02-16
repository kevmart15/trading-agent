<script lang="ts">
	import { onMount } from 'svelte';
	import { getPositions } from '$lib/services/api';
	import { formatMoney, formatPercent, pnlColor } from '$lib/utils/format';

	export let onSelectSymbol: (symbol: string) => void = () => {};

	let positions: any[] = [];

	onMount(() => {
		loadPositions();
		const interval = setInterval(loadPositions, 5000);
		return () => clearInterval(interval);
	});

	async function loadPositions() {
		try {
			positions = await getPositions();
		} catch {}
	}
</script>

<div class="bg-[#1e2130] rounded-lg p-4">
	<h3 class="text-sm font-semibold text-gray-400 uppercase mb-3">Open Positions</h3>
	{#if positions.length === 0}
		<p class="text-gray-500 text-sm">No open positions</p>
	{:else}
		<table class="w-full text-sm">
			<thead>
				<tr class="text-gray-500 text-xs uppercase">
					<th class="text-left pb-2">Symbol</th>
					<th class="text-right pb-2">Qty</th>
					<th class="text-right pb-2">Entry</th>
					<th class="text-right pb-2">Current</th>
					<th class="text-right pb-2">P&L</th>
					<th class="text-right pb-2">P&L %</th>
				</tr>
			</thead>
			<tbody>
				{#each positions as pos}
					<tr
						class="border-t border-gray-700/30 hover:bg-white/5 cursor-pointer"
						on:click={() => onSelectSymbol(pos.symbol)}
					>
						<td class="py-2 font-medium">{pos.symbol}</td>
						<td class="py-2 text-right">{pos.qty}</td>
						<td class="py-2 text-right">{formatMoney(pos.avg_entry)}</td>
						<td class="py-2 text-right">{formatMoney(pos.current_price)}</td>
						<td class="py-2 text-right {pnlColor(pos.unrealized_pl)}">{formatMoney(pos.unrealized_pl)}</td>
						<td class="py-2 text-right {pnlColor(pos.unrealized_plpc)}">{formatPercent(pos.unrealized_plpc * 100)}</td>
					</tr>
				{/each}
			</tbody>
		</table>
	{/if}
</div>
