<script lang="ts">
	import { onMount } from 'svelte';
	import { getSafetyStatus } from '$lib/services/api';
	import { formatMoney } from '$lib/utils/format';

	let safety: any = null;

	onMount(() => {
		loadSafety();
		const interval = setInterval(loadSafety, 10000);
		return () => clearInterval(interval);
	});

	async function loadSafety() {
		try {
			safety = await getSafetyStatus();
		} catch {}
	}

	function barPct(used: number, max: number) {
		return Math.min(100, (used / max) * 100);
	}

	function barColor(pct: number) {
		if (pct >= 80) return 'bg-red-500';
		if (pct >= 50) return 'bg-yellow-500';
		return 'bg-emerald-500';
	}
</script>

<div class="bg-[#1e2130] rounded-lg p-4">
	<h3 class="text-sm font-semibold text-gray-400 uppercase mb-3">Safety Limits</h3>
	{#if !safety}
		<p class="text-gray-500 text-sm">Loading...</p>
	{:else}
		<div class="space-y-3">
			<div>
				<div class="flex justify-between text-xs text-gray-400 mb-1">
					<span>Daily Loss</span>
					<span>{formatMoney(Math.abs(safety.daily_pnl))} / {formatMoney(safety.max_daily_loss)}</span>
				</div>
				<div class="w-full bg-gray-700 rounded-full h-2">
					<div class="{barColor(barPct(Math.abs(Math.min(0, safety.daily_pnl)), safety.max_daily_loss))} h-2 rounded-full transition-all" style="width: {barPct(Math.abs(Math.min(0, safety.daily_pnl)), safety.max_daily_loss)}%"></div>
				</div>
			</div>
			<div>
				<div class="flex justify-between text-xs text-gray-400 mb-1">
					<span>Trades Today</span>
					<span>{safety.trades_today} / {safety.max_trades}</span>
				</div>
				<div class="w-full bg-gray-700 rounded-full h-2">
					<div class="{barColor(barPct(safety.trades_today, safety.max_trades))} h-2 rounded-full transition-all" style="width: {barPct(safety.trades_today, safety.max_trades)}%"></div>
				</div>
			</div>
			<div>
				<div class="flex justify-between text-xs text-gray-400 mb-1">
					<span>Open Positions</span>
					<span>{safety.open_positions} / {safety.max_positions}</span>
				</div>
				<div class="w-full bg-gray-700 rounded-full h-2">
					<div class="{barColor(barPct(safety.open_positions, safety.max_positions))} h-2 rounded-full transition-all" style="width: {barPct(safety.open_positions, safety.max_positions)}%"></div>
				</div>
			</div>
			<div>
				<div class="flex justify-between text-xs text-gray-400 mb-1">
					<span>AI Calls Today</span>
					<span>{safety.ai_calls_today} / {safety.max_ai_calls}</span>
				</div>
				<div class="w-full bg-gray-700 rounded-full h-2">
					<div class="{barColor(barPct(safety.ai_calls_today, safety.max_ai_calls))} h-2 rounded-full transition-all" style="width: {barPct(safety.ai_calls_today, safety.max_ai_calls)}%"></div>
				</div>
			</div>
		</div>
	{/if}
</div>
