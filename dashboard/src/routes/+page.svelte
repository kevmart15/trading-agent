<script lang="ts">
	import AccountSummary from '$lib/components/AccountSummary.svelte';
	import Chart from '$lib/components/Chart.svelte';
	import PositionsTable from '$lib/components/PositionsTable.svelte';
	import DecisionLog from '$lib/components/DecisionLog.svelte';
	import SafetyStatus from '$lib/components/SafetyStatus.svelte';

	let selectedSymbol = 'AAPL';

	function onSelectSymbol(symbol: string) {
		selectedSymbol = symbol;
	}
</script>

<div class="space-y-4">
	<AccountSummary />

	<div class="grid grid-cols-1 lg:grid-cols-3 gap-4">
		<div class="lg:col-span-2 space-y-4">
			<div class="bg-[#1e2130] rounded-lg p-4">
				<div class="flex items-center gap-3 mb-3">
					<h3 class="text-sm font-semibold text-gray-400 uppercase">{selectedSymbol}</h3>
					<input
						type="text"
						bind:value={selectedSymbol}
						class="bg-[#0f1117] border border-gray-700 rounded px-2 py-1 text-sm w-24 text-white"
						placeholder="Symbol"
						on:change={() => selectedSymbol = selectedSymbol.toUpperCase()}
					/>
				</div>
				<Chart symbol={selectedSymbol} />
			</div>
			<PositionsTable {onSelectSymbol} />
		</div>

		<div class="space-y-4">
			<SafetyStatus />
			<DecisionLog limit={10} />
		</div>
	</div>
</div>
