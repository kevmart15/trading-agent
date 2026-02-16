<script lang="ts">
	import { onMount } from 'svelte';
	import { getAccount } from '$lib/services/api';
	import { formatMoney, formatPercent, pnlColor } from '$lib/utils/format';
	import { wsConnected } from '$lib/services/websocket';

	let account: any = null;
	let connected = false;

	wsConnected.subscribe((v) => (connected = v));

	onMount(() => {
		loadAccount();
		const interval = setInterval(loadAccount, 10000);
		return () => clearInterval(interval);
	});

	async function loadAccount() {
		try {
			account = await getAccount();
		} catch {}
	}
</script>

<div class="grid grid-cols-2 md:grid-cols-5 gap-4">
	<div class="bg-[#1e2130] rounded-lg p-4">
		<div class="text-xs text-gray-400 uppercase">Equity</div>
		<div class="text-xl font-bold mt-1">
			{account ? formatMoney(account.equity) : '—'}
		</div>
	</div>
	<div class="bg-[#1e2130] rounded-lg p-4">
		<div class="text-xs text-gray-400 uppercase">Daily P&L</div>
		<div class="text-xl font-bold mt-1 {account ? pnlColor(account.daily_pnl) : ''}">
			{account ? formatMoney(account.daily_pnl) : '—'}
			{#if account}
				<span class="text-sm">({formatPercent(account.daily_pnl_pct)})</span>
			{/if}
		</div>
	</div>
	<div class="bg-[#1e2130] rounded-lg p-4">
		<div class="text-xs text-gray-400 uppercase">Cash</div>
		<div class="text-xl font-bold mt-1">
			{account ? formatMoney(account.cash) : '—'}
		</div>
	</div>
	<div class="bg-[#1e2130] rounded-lg p-4">
		<div class="text-xs text-gray-400 uppercase">Buying Power</div>
		<div class="text-xl font-bold mt-1">
			{account ? formatMoney(account.buying_power) : '—'}
		</div>
	</div>
	<div class="bg-[#1e2130] rounded-lg p-4">
		<div class="text-xs text-gray-400 uppercase">Status</div>
		<div class="text-xl font-bold mt-1">
			<span class="inline-block w-2 h-2 rounded-full mr-2 {connected ? 'bg-emerald-400' : 'bg-red-400'}"></span>
			{connected ? 'Live' : 'Offline'}
		</div>
	</div>
</div>
