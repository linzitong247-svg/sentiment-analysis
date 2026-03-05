<script setup>
import { ref, computed } from 'vue'
import CommentInput from './components/CommentInput.vue'
import ResultCard from './components/ResultCard.vue'
import StatsChart from './components/StatsChart.vue'
import FileUploadModal from './components/FileUploadModal.vue'
import TaskProgress from './components/TaskProgress.vue'
import ExportButton from './components/ExportButton.vue'
import { analyzeComments, analyzeAsync, getStats, getCommentsByKeyword } from './api/client'

// =============================================================================
// 状态管理
// =============================================================================

// 单条评论分析结果
const results = ref([])

// 批量分析统计结果
const batchStats = ref(null)

// 当前分析ID（用于导出）
const currentAnalysisId = ref(null)

// 上传弹窗显示状态
const showUploadModal = ref(false)

// 当前任务ID（用于进度跟踪）
const currentTaskId = ref(null)

// 是否正在分析
const isAnalyzing = ref(false)

// 关键词弹窗状态
const showKeywordModal = ref(false)
const selectedKeyword = ref('')
const keywordComments = ref([])
const isLoadingKeyword = ref(false)

// =============================================================================
// 计算属性
// =============================================================================

// 单条评论统计摘要
const getSummary = computed(() => {
    const summary = {
        total: results.value.length,
        positive: 0,
        negative: 0,
        neutral: 0
    }
    results.value.forEach(item => {
        if (!item?.result?.sentiment) return
        const sentiment = item.result.sentiment
        if (sentiment === '非常满意') summary.positive++
        else if (sentiment === '不满意') summary.negative++
        else summary.neutral++
    })
    return summary
})

// 批量分析统计摘要（用于图表）
const batchSummary = computed(() => {
    if (!batchStats.value) return null
    const stats = batchStats.value
    return {
        total: stats.total_count,
        positive: stats.sentiment_stats?.find(s => s.sentiment === '非常满意')?.count || 0,
        negative: stats.sentiment_stats?.find(s => s.sentiment === '不满意')?.count || 0,
        neutral: stats.sentiment_stats?.find(s => s.sentiment === '一般')?.count || 0
    }
})

// 是否有结果
const hasResults = computed(() => {
    return results.value.length > 0 || batchStats.value !== null
})

// =============================================================================
// 事件处理
// =============================================================================

// 处理分析完成（同步模式 - 单条评论）
const handleAnalyzed = (data) => {
    results.value.unshift(data)
    currentAnalysisId.value = data.analysisId
    batchStats.value = null // 清除批量结果
}

// 处理文件上传确认
const handleFileConfirm = async (fileInfo) => {
    showUploadModal.value = false
    isAnalyzing.value = true

    try {
        const result = await analyzeAsync({ file_id: fileInfo.file_id })
        currentTaskId.value = result.task_id
    } catch (error) {
        console.error('Failed to start async analysis:', error)
        isAnalyzing.value = false
        alert('启动分析失败，请重试')
    }
}

// 处理任务完成
const handleTaskCompleted = async (resultId) => {
    currentTaskId.value = null
    isAnalyzing.value = false

    try {
        // 获取分析统计结果
        const stats = await getStats(resultId)
        currentAnalysisId.value = resultId
        batchStats.value = stats
        results.value = [] // 清除单条结果
    } catch (error) {
        console.error('Failed to get analysis results:', error)
    }
}

// 处理任务失败
const handleTaskFailed = (errorMessage) => {
    currentTaskId.value = null
    isAnalyzing.value = false
    alert(`分析失败: ${errorMessage}`)
}

// 点击关键词查看相关评论
const handleKeywordClick = async (keyword) => {
    if (!currentAnalysisId.value) return

    selectedKeyword.value = keyword
    showKeywordModal.value = true
    isLoadingKeyword.value = true
    keywordComments.value = []

    try {
        const result = await getCommentsByKeyword(currentAnalysisId.value, keyword)
        keywordComments.value = result.comments || []
    } catch (error) {
        console.error('Failed to get comments by keyword:', error)
        keywordComments.value = []
    } finally {
        isLoadingKeyword.value = false
    }
}

// 关闭关键词弹窗
const closeKeywordModal = () => {
    showKeywordModal.value = false
    selectedKeyword.value = ''
    keywordComments.value = []
}

// 获取情感样式类
const getSentimentClass = (sentiment) => {
    const map = {
        '非常满意': 'positive',
        '一般': 'neutral',
        '不满意': 'negative'
    }
    return map[sentiment] || 'neutral'
}
</script>

<template>
    <div class="app">
        <!-- 头部 -->
        <header class="header">
            <h1>评论情感分析系统</h1>
            <p>基于 DeepSeek AI 的智能情感分析</p>
        </header>

        <!-- 主要内容 -->
        <main class="main">
            <!-- 输入区域 -->
            <div class="input-section">
                <!-- 操作按钮 -->
                <div class="action-buttons">
                    <button class="upload-btn" @click="showUploadModal = true">
                        📁 上传文件
                    </button>
                </div>

                <!-- 评论输入 -->
                <CommentInput @analyzed="handleAnalyzed" />
            </div>

            <!-- 任务进度显示 -->
            <TaskProgress
                v-if="currentTaskId"
                :task-id="currentTaskId"
                @completed="handleTaskCompleted"
                @failed="handleTaskFailed"
            />

            <!-- 结果展示 -->
            <div v-if="hasResults" class="results-section">
                <!-- 导出按钮 -->
                <div class="export-section">
                    <h2>分析结果</h2>
                    <ExportButton
                        v-if="currentAnalysisId"
                        :analysis-id="currentAnalysisId"
                    />
                </div>

                <!-- 单条评论结果卡片 -->
                <div v-if="results.length > 0" class="results-grid">
                    <ResultCard
                        v-for="(item, index) in results"
                        :key="index"
                        :data="item"
                    />
                </div>

                <!-- 批量分析统计 -->
                <div v-if="batchStats" class="batch-stats">
                    <div class="stats-card">
                        <h3>📊 分析统计</h3>
                        <p class="total-count">共分析 <strong>{{ batchStats.total_count }}</strong> 条评论</p>

                        <div class="sentiment-breakdown">
                            <div v-for="stat in batchStats.sentiment_stats" :key="stat.sentiment"
                                 :class="['sentiment-item', stat.sentiment === '非常满意' ? 'positive' : stat.sentiment === '不满意' ? 'negative' : 'neutral']">
                                <span class="sentiment-name">{{ stat.sentiment }}</span>
                                <span class="sentiment-count">{{ stat.count }} 条</span>
                                <span class="sentiment-percent">{{ stat.percentage }}%</span>
                            </div>
                        </div>

                        <div v-if="batchStats.keyword_stats && batchStats.keyword_stats.length > 0" class="keywords-section">
                            <h4>🔑 高频关键词 <small style="color: #999; font-weight: normal;">(点击查看相关评论)</small></h4>
                            <div class="keywords-list">
                                <span
                                    v-for="kw in batchStats.keyword_stats.slice(0, 10)"
                                    :key="kw.keyword"
                                    class="keyword-tag clickable"
                                    @click="handleKeywordClick(kw.keyword)"
                                >
                                    {{ kw.keyword }} <small>({{ kw.count }})</small>
                                </span>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 单条评论统计图表 -->
                <StatsChart v-if="results.length > 0" :summary="getSummary" />
            </div>

            <!-- 空状态 -->
            <div v-else class="empty-state">
                <p>暂无分析结果，请输入评论或上传文件开始分析！</p>
            </div>
        </main>

        <!-- 上传弹窗 -->
        <FileUploadModal
            :visible="showUploadModal"
            @close="showUploadModal = false"
            @confirm="handleFileConfirm"
        />

        <!-- 关键词评论弹窗 -->
        <div v-if="showKeywordModal" class="modal-overlay" @click.self="closeKeywordModal">
            <div class="keyword-modal">
                <div class="modal-header">
                    <h3>包含"{{ selectedKeyword }}"的评论</h3>
                    <button class="close-btn" @click="closeKeywordModal">&times;</button>
                </div>
                <div class="modal-body">
                    <div v-if="isLoadingKeyword" class="loading">加载中...</div>
                    <div v-else-if="keywordComments.length === 0" class="no-data">暂无相关评论</div>
                    <div v-else class="comments-list">
                        <div v-for="(item, index) in keywordComments" :key="index" class="comment-item">
                            <p class="comment-text">{{ item.comment }}</p>
                            <div class="comment-meta">
                                <span :class="['sentiment-badge', getSentimentClass(item.sentiment)]">
                                    {{ item.sentiment }}
                                </span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

    </div>
</template>

<style scoped>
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
    max-width: 1000px;
    width: 100%;
    margin: 0 auto;
    padding: 20px;
}

.input-section {
    background: white;
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 24px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.action-buttons {
    display: flex;
    gap: 12px;
    margin-bottom: 16px;
}

.upload-btn {
    padding: 12px 24px;
    background: #4a90d2;
    color: white;
    border: none;
    border-radius: 8px;
    font-size: 16px;
    cursor: pointer;
    transition: background 0.2s;
}

.upload-btn:hover {
    background: #357abd;
}

.results-section {
    margin-top: 24px;
}

.export-section {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
}

.export-section h2{
    color: #333;
    font-size: 20px;
}

.results-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 16px;
}

.batch-stats {
    margin-bottom: 20px;
}

.stats-card {
    background: white;
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.stats-card h3 {
    margin: 0 0 16px 0;
    color: #333;
}

.total-count {
    font-size: 16px;
    color: #666;
    margin-bottom: 20px;
}

.sentiment-breakdown {
    display: flex;
    flex-direction: column;
    gap: 12px;
    margin-bottom: 20px;
}

.sentiment-item {
    display: flex;
    align-items: center;
    padding: 12px 16px;
    border-radius: 8px;
    gap: 12px;
}

.sentiment-item.positive {
    background: #e8f5e9;
    border-left: 4px solid #4caf50;
}

.sentiment-item.negative {
    background: #ffebee;
    border-left: 4px solid #f44336;
}

.sentiment-item.neutral {
    background: #e3f2fd;
    border-left: 4px solid #2196f3;
}

.sentiment-name {
    flex: 1;
    font-weight: bold;
}

.sentiment-count {
    color: #666;
}

.sentiment-percent {
    font-weight: bold;
    min-width: 60px;
    text-align: right;
}

.keywords-section h4 {
    margin: 0 0 12px 0;
    color: #333;
}

.keywords-list {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.keyword-tag {
    display: inline-block;
    padding: 6px 12px;
    background: #f5f5f5;
    border-radius: 16px;
    font-size: 14px;
    color: #666;
}

.keyword-tag.clickable {
    cursor: pointer;
    transition: all 0.2s;
}

.keyword-tag.clickable:hover {
    background: #4a90d2;
    color: white;
}

.keyword-tag.clickable:hover small {
    color: rgba(255, 255, 255, 0.8);
}

.keyword-tag small {
    color: #999;
}

/* 关键词弹窗样式 */
.modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 1000;
}

.keyword-modal {
    background: white;
    border-radius: 12px;
    width: 90%;
    max-width: 600px;
    max-height: 80vh;
    overflow: hidden;
    display: flex;
    flex-direction: column;
}

.modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 20px;
    border-bottom: 1px solid #eee;
}

.modal-header h3 {
    margin: 0;
    font-size: 18px;
    color: #333;
}

.close-btn {
    background: none;
    border: none;
    font-size: 24px;
    cursor: pointer;
    color: #999;
    padding: 0;
    line-height: 1;
}

.close-btn:hover {
    color: #333;
}

.modal-body {
    padding: 20px;
    overflow-y: auto;
    flex: 1;
}

.loading, .no-data {
    text-align: center;
    padding: 40px;
    color: #999;
}

.comments-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.comment-item {
    background: #f8f9fa;
    border-radius: 8px;
    padding: 16px;
}

.comment-text {
    margin: 0 0 10px 0;
    color: #333;
    line-height: 1.6;
}

.comment-meta {
    display: flex;
    justify-content: flex-end;
}

.sentiment-badge {
    padding: 4px 12px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: bold;
}

.sentiment-badge.positive {
    background: #e8f5e9;
    color: #2e7d32;
}

.sentiment-badge.negative {
    background: #ffebee;
    color: #c62828;
}

.sentiment-badge.neutral {
    background: #e3f2fd;
    color: #1565c0;
}

.empty-state {
    text-align: center;
    padding: 60px 20px;
    color: #999;
}

.empty-state p {
    font-size: 18px;
}
</style>
