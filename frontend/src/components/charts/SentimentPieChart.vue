<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts/core'
import { PieChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'

// Register ECharts modules
echarts.use([
  PieChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  CanvasRenderer
])

const props = defineProps({
  positive: { type: Number, default: 0 },
  neutral: { type: Number, default: 0 },
  negative: { type: Number, default: 0 }
})

const chartRef = ref(null)
let chartInstance = null
let resizeObserver = null

function getColors() {
  const style = getComputedStyle(document.documentElement)
  return {
    positive: style.getPropertyValue('--color-positive').trim() || '#10b981',
    neutral: style.getPropertyValue('--color-neutral').trim() || '#f59e0b',
    negative: style.getPropertyValue('--color-negative').trim() || '#ef4444',
    text: style.getPropertyValue('--color-text-primary').trim() || '#e6edf3',
    textSecondary: style.getPropertyValue('--color-text-secondary').trim() || '#7d8590',
    surface: style.getPropertyValue('--color-surface').trim() || '#1e2329'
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
  const total = props.positive + props.neutral + props.negative

  const option = {
    tooltip: {
      trigger: 'item',
      backgroundColor: '#21262d',
      borderColor: 'rgba(255,255,255,0.08)',
      textStyle: { color: '#e6edf3' },
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      bottom: '5%',
      textStyle: { color: colors.textSecondary, fontSize: 12 },
      itemWidth: 10,
      itemHeight: 10,
      itemGap: 20
    },
    series: [{
      type: 'pie',
      radius: ['45%', '70%'],
      center: ['50%', '45%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 6,
        borderColor: colors.surface,
        borderWidth: 3
      },
      label: {
        show: true,
        position: 'center',
        formatter: () => `{total|${total}}\n{label|总评论}`,
        rich: {
          total: {
            fontSize: 28,
            fontWeight: 'bold',
            fontFamily: 'JetBrains Mono, monospace',
            color: colors.text,
            lineHeight: 36
          },
          label: {
            fontSize: 12,
            color: colors.textSecondary,
            lineHeight: 20
          }
        }
      },
      emphasis: {
        label: { show: true, fontSize: 16, fontWeight: 'bold' },
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      },
      labelLine: { show: false },
      data: [
        { value: props.positive, name: '非常满意', itemStyle: { color: colors.positive } },
        { value: props.neutral, name: '一般', itemStyle: { color: colors.neutral } },
        { value: props.negative, name: '不满意', itemStyle: { color: colors.negative } }
      ],
      animationType: 'scale',
      animationEasing: 'elasticOut',
      animationDuration: 1000
    }]
  }

  chartInstance.setOption(option, { notMerge: true })
}

function handleResize() {
  chartInstance?.resize()
}

watch(() => [props.positive, props.neutral, props.negative], updateChart)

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
