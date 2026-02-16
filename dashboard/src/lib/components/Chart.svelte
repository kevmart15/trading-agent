<script lang="ts">
	import { onMount, onDestroy } from 'svelte';
	import { createChart, type IChartApi, type ISeriesApi } from 'lightweight-charts';
	import { latestBar } from '$lib/services/websocket';

	export let symbol = 'AAPL';
	export let initialBars: any[] = [];

	let chartContainer: HTMLDivElement;
	let chart: IChartApi;
	let candleSeries: ISeriesApi<'Candlestick'>;
	let volumeSeries: ISeriesApi<'Histogram'>;

	const unsubscribe = latestBar.subscribe((data) => {
		if (!data || !candleSeries || data.symbol !== symbol) return;
		const bar = data.bar;
		const time = Math.floor(new Date(bar.timestamp).getTime() / 1000);
		candleSeries.update({
			time,
			open: bar.open,
			high: bar.high,
			low: bar.low,
			close: bar.close,
		});
		if (volumeSeries) {
			volumeSeries.update({
				time,
				value: bar.volume,
				color: bar.close >= bar.open ? '#26a69a80' : '#ef535080',
			});
		}
	});

	onMount(() => {
		chart = createChart(chartContainer, {
			width: chartContainer.clientWidth,
			height: 450,
			layout: {
				background: { type: 'solid', color: '#1e2130' },
				textColor: '#8b8fa3',
			},
			grid: {
				vertLines: { color: '#2a2d3e' },
				horzLines: { color: '#2a2d3e' },
			},
			timeScale: { timeVisible: true, secondsVisible: false },
			crosshair: { mode: 0 },
		});

		candleSeries = chart.addCandlestickSeries({
			upColor: '#26a69a',
			downColor: '#ef5350',
			borderVisible: false,
			wickUpColor: '#26a69a',
			wickDownColor: '#ef5350',
		});

		volumeSeries = chart.addHistogramSeries({
			priceFormat: { type: 'volume' },
			priceScaleId: 'volume',
		});

		chart.priceScale('volume').applyOptions({
			scaleMargins: { top: 0.8, bottom: 0 },
		});

		if (initialBars.length) {
			const candles = initialBars.map((b: any) => ({
				time: Math.floor(new Date(b.timestamp).getTime() / 1000),
				open: b.open,
				high: b.high,
				low: b.low,
				close: b.close,
			}));
			candleSeries.setData(candles);

			const volumes = initialBars.map((b: any) => ({
				time: Math.floor(new Date(b.timestamp).getTime() / 1000),
				value: b.volume,
				color: b.close >= b.open ? '#26a69a80' : '#ef535080',
			}));
			volumeSeries.setData(volumes);
		}

		chart.timeScale().fitContent();

		const ro = new ResizeObserver(() => {
			chart.applyOptions({ width: chartContainer.clientWidth });
		});
		ro.observe(chartContainer);

		return () => ro.disconnect();
	});

	onDestroy(() => {
		unsubscribe();
		chart?.remove();
	});
</script>

<div bind:this={chartContainer} class="w-full rounded-lg overflow-hidden"></div>
