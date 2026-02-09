<script setup>
import { ref, computed } from 'vue';
import CommentInput from './components/CommentInput.vue';
import ResultCard from './components/ResultCard.vue';
import StatsChart from './components/StatsChart.vue';

// 存储分析结果
const results = ref([]);

// 处理分析完成
const handleAnalyzed = (data) => {
    results.value.unshift(data);
};

// 新增：添加这段 getSummary 计算属性
const getSummary = computed(() => {
    const summary = {
        total: results.value.length,
        positive: 0,
        negative: 0,
        neutral: 0
    };
    results.value.forEach(item => {
        if (!item?.result?.sentiment) return;
        const sentiment = item.result.sentiment;
        if (sentiment === '非常满意') summary.positive++;
        else if (sentiment === '不满意') summary.negative++;
        else if (sentiment === '一般') summary.neutral++;
    });
    return summary;
});
</script>

<template>
    <div class="app">
        <header class="header">
            <h1>评论情感分析系统</h1>
            <p>基于 FastAPI + Vue 的情感分析应用</p>
        </header>

        <main class="main">
            <CommentInput @analyzed="handleAnalyzed" />

            <div v-if="results.length > 0" class="results-section">
                <h2>分析结果 ({{ results.length }})</h2>

                <ResultCard
                    v-for="(item, index) in results"
                    :key="index"
                    :data="item"
                />

                <!-- 统计图表 -->
                <StatsChart
                    v-if="results.length > 0"
                    :summary="getSummary"
                />
            </div>

            <div v-else class="empty-state">
                <p>暂无分析结果，请输入评论开始分析！</p>
            </div>
        </main>

        <footer class="footer">
            <p>&copy; 2024 评论情感分析系统</p>
        </footer>
    </div>
</template>

<style>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
    background: #f5f5f5;
}

.app {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}

.header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 40px 20px;
    text-align: center;
}

.header h1 {
    font-size: 32px;
    margin-bottom: 10px;
}

.header p {
    font-size: 16px;
    opacity: 0.9;
}

.main {
    flex: 1;
    max-width: 800px;
    width: 100%;
    margin: 0 auto;
    padding: 40px 20px;
}

.results-section h2 {
    margin-bottom: 20px;
    color: #333;
}

/* ResultCard 卡片样式（阴影加深） */
.result-card {
    background: white;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15); /* 阴影加深，更有立体感 */
    padding: 20px;
    margin-bottom: 16px;
    color: #333;
}

.result-card h3 {
    color: #667eea;
    margin-bottom: 12px;
    font-size: 18px;
}

.result-card p {
    margin-bottom: 8px;
    font-size: 16px;
    line-height: 1.5;
}

.result-card .keywords {
    color: #764ba2;
    font-weight: 500;
}

/* 统计信息卡片样式（修复白色数字） */
.stats-chart {
    background: white;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15); /* 和 ResultCard 保持一致的阴影 */
    padding: 20px;
    margin-top: 20px;
    color: #333; /* 确保统计卡片内的文字都是深灰色 */
}
/* 如果上面的类名不对，用这个万能写法（覆盖所有输入区标题） */
.comment-input > div:first-child,
.comment-input > h2,
.comment-input > h3 {
    color: #333 !important;
}

.stats-chart h3 {
    color: #667eea;
    margin-bottom: 16px;
    font-size: 18px;
    text-align: center;
}

.stats-chart p {
    margin-bottom: 8px;
    font-size: 16px;
    color: #333; /* 强制数字颜色为深灰，避免白色 */
    display: flex;
    justify-content: space-between;
}

.empty-state {
    text-align: center;
    padding: 60px 20px;
    color: #999;
}

.empty-state p {
    font-size: 18px;
}

.footer {
    background: #333;
    color: white;
    text-align: center;
    padding: 20px;
    margin-top: auto;
}

.footer p {
    margin: 0;
    font-size: 14px;
}
</style>
