<template>
    <div class="stats-chart">
        <h3>统计信息</h3>

        <div v-if="summary" class="stats">
            <div class="stat-item">
                <span class="label">总计：</span>
                <span class="value">{{ summary.total }}</span>
            </div>

            <div class="stat-item positive">
                <span class="label">非常满意：</span>
                <span class="value">{{ summary.positive }}</span>
            </div>

            <div class="stat-item neutral">
                <span class="label">一般：</span>
                <span class="value">{{ summary.neutral }}</span>
            </div>

            <div class="stat-item negative">
                <span class="label">不满意：</span>
                <span class="value">{{ summary.negative }}</span>
            </div>
        </div>

        <!-- 简单的柱状图 -->
        <div v-if="summary" class="chart">
            <div class="bar-container">
                <div class="bar positive" :style="{ width: getPercentage(summary.positive) + '%' }"></div>
                <span class="bar-label">非常满意 {{ getPercentage(summary.positive) }}%</span>
            </div>

            <div class="bar-container">
                <div class="bar neutral" :style="{ width: getPercentage(summary.neutral) + '%' }"></div>
                <span class="bar-label">一般 {{ getPercentage(summary.neutral) }}%</span>
            </div>

            <div class="bar-container">
                <div class="bar negative" :style="{ width: getPercentage(summary.negative) + '%' }"></div>
                <span class="bar-label">不满意 {{ getPercentage(summary.negative) }}%</span>
            </div>
        </div>
    </div>
</template>

<script setup>
import { defineProps } from 'vue';

const props = defineProps({
    summary: {
        type: Object,
        default: null
    }
});

// 计算百分比
const getPercentage = (value) => {
    if (!props.summary || props.summary.total === 0) return 0;
    return ((value / props.summary.total) * 100).toFixed(1);
};
</script>

<style scoped>
.stats-chart {
    padding: 20px;
    background: #f9f9f9;
    border-radius: 8px;
    margin-top: 20px;
}

.stats-chart h3 {
    margin-top: 0;
    margin-bottom: 15px;
    color: #333;
}

.stats {
    margin-bottom: 20px;
}

.stat-item {
    display: flex;
    justify-content: space-between;
    padding: 8px 0;
    border-bottom: 1px solid #eee;
}

.stat-item .label {
    color: #666;
}

.stat-item .value {
    font-weight: bold;
}

.chart {
    margin-top: 20px;
}

.bar-container {
    display: flex;
    align-items: center;
    margin-bottom: 10px;
}

.bar {
    height: 24px;
    border-radius: 4px;
    transition: width 0.3s ease;
    min-width: 2px;
}

.bar.positive {
    background: #28a745;
}

.bar.negative {
    background: #dc3545;
}

.bar.neutral {
    background: #6c757d;
}

.bar-label {
    margin-left: 10px;
    font-size: 12px;
    color: #666;
}
</style>
