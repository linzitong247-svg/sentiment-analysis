<template>
    <div class="result-card">
        <h3>分析结果</h3>

        <div class="comment-content">
            <strong>评论：</strong>{{ data.comment }}
        </div>

        <div class="sentiment-result">
            <strong>情感：</strong>
            <span :class="['sentiment-label', sentimentClass(data.result.sentiment)]">
                {{ data.result.sentiment }}
            </span>
        </div>

        <div v-if="data.result.keywords && data.result.keywords.length > 0" class="keywords">
            <strong>关键词：</strong>
            <span v-for="(keyword, index) in data.result.keywords" :key="index" class="keyword">
                {{ keyword }}
            </span>
        </div>
    </div>
</template>

<script setup>
import { defineProps } from 'vue';

// 定义 props
const props = defineProps({
    data: {
        type: Object,
        required: true
    }
});

// 根据中文情感值返回 CSS 类名
const sentimentClass = (sentiment) => {
    const map = {
        '非常满意': 'positive',
        '一般': 'neutral',
        '不满意': 'negative'
    };
    return map[sentiment] || 'neutral';
};
</script>

<style scoped>
.result-card {
    padding: 20px;
    background: #f5f5f5;
    border-radius: 8px;
    margin-top: 20px;
}

.result-card h3 {
    margin-top: 0;
    margin-bottom: 15px;
    color: #333;
}

.comment-content {
    margin-bottom: 15px;
    padding: 10px;
    background: white;
    border-radius: 4px;
}

.sentiment-result {
    margin-bottom: 10px;
}

.sentiment-label {
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: bold;
}

.sentiment-label.positive {
    background: #d4edda;
    color: #155724;
}

.sentiment-label.negative {
    background: #f8d7da;
    color: #721c24;
}

.sentiment-label.neutral {
    background: #e2e3e5;
    color: #383d41;
}

.keywords {
    margin-top: 10px;
}

.keyword {
    display: inline-block;
    padding: 4px 10px;
    margin: 4px 4px 0 0;
    background: #fff;
    border: 1px solid #ddd;
    border-radius: 12px;
    font-size: 12px;
    color: #666;
}
</style>
