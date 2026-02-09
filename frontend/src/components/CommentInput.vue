<template>
    <div class="comment-input">
        <h2>评论情感分析</h2>

        <textarea
            v-model="comment"
            placeholder="输入你想分析的评论..."
            rows="4"
        ></textarea>

        <button
            @click="analyzeComment"
            :disabled="loading || !comment.trim()"
        >
            {{ loading ? '分析中...' : '开始分析' }}
        </button>
    </div>
</template>

<script setup>
import { ref } from 'vue';
import { analyzeComments } from '../api/client.js';

// 定义 emit，用于向父组件发送事件
const emit = defineEmits(['analyzed']);

// 响应式数据
const comment = ref('');
const loading = ref(false);

// 分析评论
const analyzeComment = async () => {
    if (!comment.value.trim()) return;

    loading.value = true;

    try {
        const result = await analyzeComments([comment.value]);
		

        // 发送结果给父组件
        emit('analyzed', {
            comment: comment.value,
            result: result.results[0]
        });

        // 清空输入框
        comment.value = '';
    } catch (error) {
        console.error('分析失败:', error);
        alert('分析失败，请检查：\n1. 后端是否启动\n2. 网络连接是否正常');
    } finally {
        loading.value = false;
    }
};
</script>

<style scoped>
.comment-input {
    margin-bottom: 20px;
}

textarea {
    width: 100%;
    padding: 10px;
    margin-bottom: 10px;
    border: 1px solid #ddd;
    border-radius: 4px;
    font-size: 14px;
    resize: vertical;
}

button {
    padding: 10px 20px;
    background: #42b983;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    font-size: 14px;
}

button:hover:not(:disabled) {
    background: #3aa876;
}

button:disabled {
    background: #ccc;
    cursor: not-allowed;
}
</style>
