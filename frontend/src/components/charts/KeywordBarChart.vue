<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts/core'
import { BarChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

// Register ECharts modules
echarts.use([
  BarChart,
  GridComponent,
  TooltipComponent,
  CanvasRenderer
])

const props = defineProps({
  keywords: {
    type: Array,
    default: () => []
  }
})

const chartRef = ref(null)
let chartInstance = null
let resizeObserver = null

function getColors() {
  const style = getComputedStyle(document.documentElement)
  return {
    primary: style.getPropertyValue('--color-primary').trim() || '#3b82f6',
    text: style.getPropertyValue('--color-text-primary').trim() || '#e6edf3',
    textSecondary: style.getPropertyValue('--color-text-secondary').trim() || '#7d8590',
    border: style.getPropertyValue('--color-border').trim() || 'rgba(255,255,255,0.08)'
  }
}

function initChart() {
  if (!chartRef.value) return

  chartInstance = echarts.init(chartRef.value, null, { renderer: 'canvas' })
  updateChart()
}

function updateChart() {
  if (!chartInstance) return

  const colors = getColors()
  const data = props.keywords.slice().reverse()
  const keywords = data.map(k => k.keyword)
  const counts = data.map(k => k.count)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: '#21262d',
      borderColor: colors.border,
      textStyle: { color: colors.text },
      formatter: (params) => {
        const item = params[0]
        return `${item.name}<br/><strong>${item.value}</strong> 次`
      }
    },
    grid: {
      left: '3%',
      right: '12%',
      top: '3%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      axisLabel: { color: colors.textSecondary, fontSize: 11 },
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: {
        lineStyle: { color: 'rgba(255,255,255,0.05)' }
      }
    },
    yAxis: {
      type: 'category',
      data: keywords,
      axisLabel: { color: colors.text, fontSize: 12 },
      axisLine: { show: false },
      axisTick: { show: false }
    },
    series: [{
      type: 'bar',
      data: counts,
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
          { offset: 0, color: colors.primary },
          { offset: 1, color: '#60a5fa' }
        ]),
        borderRadius: [0, 4, 4, 0]
      },
      barWidth: '60%',
      label: {
        show: true,
        position: 'right',
        color: colors.textSecondary,
        fontSize: 11,
        fontFamily: 'JetBrains Mono, monospace'
      },
      animationDuration: 800,
      animationEasing: 'cubicOut'
    }]
  }

  chartInstance.setOption(option, { notMerge: true })
}

function handleResize() {
  chartInstance?.resize()
}

watch(() => props.keywords, updateChart, { deep: true })

onMounted(() => {
  initChart()
  resizeObserver = new ResizeObserver(handleResize)
  if (chartRef.value) {
    resizeObserver.observe(chartRef.value)
  }
})

onUnmounted(() => {
  resizeObserver?.disconnect()
  chartInstance?.dispose()
})
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 280px;
}
</style>
