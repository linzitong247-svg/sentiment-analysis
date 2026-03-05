import axios from 'axios';

// 创建 axios 实例
const client = axios.create({
    baseURL: 'http://localhost:8000',
    timeout: 60000,  // 增加超时时间，适应大文件处理
});

// =============================================================================
// V1 接口
// =============================================================================

// 分析评论（同步）
export const analyzeComments = async (comments) => {
    const response = await client.post('/api/analyze', { comments });
    return response.data;
};

// 获取历史记录
export const getHistory = async (limit = 20, skip = 0) => {
    const response = await client.get('/api/history', { params: { limit, skip } });
    return response.data;
};

// 获取统计信息
export const getStats = async (analysisId) => {
    const response = await client.get(`/api/stats/${analysisId}`);
    return response.data;
};

// =============================================================================
// V2 新增接口
// =============================================================================

// 文件上传
export const uploadFile = async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await client.post('/api/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
};

// 异步分析
export const analyzeAsync = async (data) => {
    const response = await client.post('/api/analyze-async', data);
    return response.data;
};

// 查询任务状态
export const getTaskStatus = async (taskId) => {
    const response = await client.get(`/api/task/${taskId}`);
    return response.data;
};

// 根据关键词查询评论
export const getCommentsByKeyword = async (analysisId, keyword) => {
    const response = await client.get(`/api/analysis/${analysisId}/keyword/${encodeURIComponent(keyword)}`);
    return response.data;
};

// 导出结果
export const exportResult = async (analysisId, format = 'xlsx') => {
    const response = await client.get(`/api/export/${analysisId}`, {
        params: { format },
        responseType: 'blob'
    });
    return response.data;
};

// 下载导出文件
export const downloadExport = async (analysisId, format = 'xlsx') => {
    const blob = await exportResult(analysisId, format);
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `analysis_${analysisId}.${format}`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
};
