<script lang="ts">
	import '../app.css';
	import { onMount, onDestroy } from 'svelte';
	import { connectWebSocket, disconnectWebSocket } from '$lib/services/websocket';
	import { page } from '$app/stores';

	onMount(() => connectWebSocket());
	onDestroy(() => disconnectWebSocket());

	const nav = [
		{ href: '/', label: 'Dashboard' },
		{ href: '/decisions', label: 'Decisions' },
		{ href: '/trades', label: 'Trades' },
		{ href: '/settings', label: 'Settings' },
	];
</script>

<div class="min-h-screen">
	<header class="bg-[#1a1d29] border-b border-gray-700/30 px-6 py-3 flex items-center gap-8">
		<h1 class="text-lg font-bold text-white">Trading Agent</h1>
		<nav class="flex gap-4">
			{#each nav as item}
				<a
					href={item.href}
					class="text-sm px-3 py-1 rounded transition-colors
						{$page.url.pathname === item.href
							? 'bg-blue-600/20 text-blue-400'
							: 'text-gray-400 hover:text-white'}"
				>
					{item.label}
				</a>
			{/each}
		</nav>
	</header>
	<main class="p-6">
		<slot />
	</main>
</div>
