<script lang="ts">
	import { onMount } from 'svelte';
	import { getTrades } from '$lib/services/api';
	import { formatMoney, formatDate } from '$lib/utils/format';

	let trades: any[] = [];

	onMount(async () => {
		try {
			trades = await getTrades(200);
		} catch {}
	});
</script>

<h2 class="text-xl font-bold mb-4">Trade History</h2>

<div class="bg-[#1e2130] rounded-lg p-4 overflow-x-auto">
	{#if trades.length === 0}
		<p class="text-gray-500">No trades yet</p>
	{:else}
		<table class="w-full text-sm">
			<thead>
				<tr class="text-gray-500 text-xs uppercase">
					<th class="text-left pb-2">Time</th>
					<th class="text-left pb-2">Symbol</th>
					<th class="text-left pb-2">Side</th>
					<th class="text-right pb-2">Qty</th>
					<th class="text-right pb-2">Fill Price</th>
					<th class="text-left pb-2">Status</th>
					<th class="text-left pb-2">Reason</th>
				</tr>
			</thead>
			<tbody>
				{#each trades as t}
					<tr class="border-t border-gray-700/30">
						<td class="py-2 text-gray-400">{formatDate(t.created_at)}</td>
						<td class="py-2 font-medium">{t.symbol}</td>
						<td class="py-2 {t.side === 'buy' ? 'text-emerald-400' : 'text-red-400'} uppercase font-bold text-xs">
							{t.side}
						</td>
						<td class="py-2 text-right">{t.qty}</td>
						<td class="py-2 text-right">{t.fill_price ? formatMoney(t.fill_price) : '—'}</td>
						<td class="py-2">
							<span class="text-xs px-2 py-0.5 rounded
								{t.status === 'FILLED' ? 'bg-emerald-900/50 text-emerald-400' :
								 t.status === 'REJECTED' ? 'bg-red-900/50 text-red-400' :
								 'bg-gray-700/50 text-gray-400'}">
								{t.status}
							</span>
						</td>
						<td class="py-2 text-gray-500 text-xs max-w-xs truncate">{t.reason}</td>
					</tr>
				{/each}
			</tbody>
		</table>
	{/if}
</div>
