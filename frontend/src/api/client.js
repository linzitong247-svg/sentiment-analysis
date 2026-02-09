import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000',
    timeout: 30000,
});

// 分析评论
export const analyzeComments = async (comments) => {
    const response = await client.post('/api/analyze', { comments });
    return response.data;
};

// 获取历史记录
export const getHistory = async (taskId) => {
    const response = await client.get(`/api/history/${taskId}`);
    return response.data;
};

// 获取统计信息
export const getStats = async (taskId) => {
    const response = await client.get(`/api/stats/${taskId}`);
    return response.data;
};
