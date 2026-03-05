<script setup>
import { ref, computed } from 'vue'
import ResultCard from './components/ResultCard.vue'
import AppSidebar from './components/AppSidebar.vue'
import MobileHeader from './components/MobileHeader.vue'
import FileUploadModal from './components/FileUploadModal.vue'
import TaskProgress from './components/TaskProgress.vue'
import SentimentPieChart from './components/charts/SentimentPieChart.vue'
import KeywordBarChart from './components/charts/KeywordBarChart.vue'
import { ThumbsUp, Minus, ThumbsDown, FileText, Hash, BarChart3, Tag } from 'lucide-vue-next'
import { analyzeAsync, getStats, getCommentsByKeyword, downloadExport } from './api/client'

// =============================================================================
// 状态管理
// =============================================================================

const results = ref([])
const batchStats = ref(null)
const currentAnalysisId = ref(null)
const showUploadModal = ref(false)
const currentTaskId = ref(null)
const exportFormat = ref('xlsx')

const showKeywordModal = ref(false)
const selectedKeyword = ref('')
const keywordComments = ref([])
const isLoadingKeyword = ref(false)

// =============================================================================
// 计算属性
// =============================================================================

const statsSummary = computed(() => {
  if (batchStats.value) {
    const stats = batchStats.value
    return {
      total: stats.total_count,
      positive: stats.sentiment_stats?.find(s => s.sentiment === '非常满意')?.count || 0,
      negative: stats.sentiment_stats?.find(s => s.sentiment === '不满意')?.count || 0,
      neutral: stats.sentiment_stats?.find(s => s.sentiment === '一般')?.count || 0
    }
  }
  const summary = { total: results.value.length, positive: 0, negative: 0, neutral: 0 }
  results.value.forEach(item => {
    if (!item?.result?.sentiment) return
    const sentiment = item.result.sentiment
    if (sentiment === '非常满意') summary.positive++
    else if (sentiment === '不满意') summary.negative++
    else summary.neutral++
  })
  return summary
})

const keywordData = computed(() => {
  if (!batchStats.value?.keyword_stats) return []
  return batchStats.value.keyword_stats
    .sort((a, b) => b.count - a.count)
    .slice(0, 10)
    .map(k => ({ keyword: k.keyword, count: k.count }))
})

const hasResults = computed(() => results.value.length > 0 || batchStats.value !== null)

// =============================================================================
// 事件处理
// =============================================================================

const handleFileConfirm = async (fileInfo) => {
  showUploadModal.value = false
  try {
    const result = await analyzeAsync({ file_id: fileInfo.file_id })
    currentTaskId.value = result.task_id
  } catch (error) {
    console.error('Failed to start async analysis:', error)
    alert('启动分析失败，请重试')
  }
}

const handleTaskCompleted = async (resultId) => {
  currentTaskId.value = null
  try {
    const stats = await getStats(resultId)
    currentAnalysisId.value = resultId
    batchStats.value = stats
    results.value = []
  } catch (error) {
    console.error('Failed to get analysis results:', error)
  }
}

const handleTaskFailed = (errorMessage) => {
  currentTaskId.value = null
  alert(`分析失败: ${errorMessage}`)
}

const handleKeywordClick = async (keyword) => {
  if (!currentAnalysisId.value) {
    alert('请先进行分析')
    return
  }
  selectedKeyword.value = keyword
  showKeywordModal.value = true
  isLoadingKeyword.value = true
  keywordComments.value = []
  console.log('Querying keyword:', keyword, 'for analysisId:', currentAnalysisId.value)
  try {
    const result = await getCommentsByKeyword(currentAnalysisId.value, keyword)
    console.log('Keyword query result:', result)
    keywordComments.value = result.comments || []
  } catch (error) {
    console.error('Failed to get comments by keyword:', error)
    keywordComments.value = []
  } finally {
    isLoadingKeyword.value = false
  }
}

const closeKeywordModal = () => {
  showKeywordModal.value = false
  selectedKeyword.value = ''
  keywordComments.value = []
}

const handleExport = async () => {
  if (!currentAnalysisId.value) {
    alert('暂无数据可导出，请先上传文件进行分析')
    return
  }
  try {
    await downloadExport(currentAnalysisId.value, exportFormat.value)
  } catch (error) {
    console.error('Export failed:', error)
    alert('导出失败，请重试')
  }
}

const getSentimentClass = (sentiment) => {
  const map = { '非常满意': 'positive', '一般': 'neutral', '不满意': 'negative' }
  return map[sentiment] || 'neutral'
}
</script>

<template>
  <div class="app-layout">
    <!-- 侧边栏 -->
    <AppSidebar
      @upload="showUploadModal = true"
      @export="handleExport"
      @format-change="exportFormat = $event"
    />

    <!-- 移动端头部 -->
    <MobileHeader />

    <!-- 主内容区 -->
    <main class="main-content">
      <!-- ========== 进度区 ========== -->
      <section v-if="currentTaskId" class="section">
        <TaskProgress
          :task-id="currentTaskId"
          @completed="handleTaskCompleted"
          @failed="handleTaskFailed"
        />
      </section>

      <!-- ========== 数据概览区 ========== -->
      <section class="section">
        <div class="section-header">
          <h2 class="section-title">
            <Hash :size="16" />
            数据概览
          </h2>
          <span v-if="hasResults" class="total-badge">共 {{ statsSummary.total }} 条评论</span>
          <span v-else class="total-badge empty">暂无数据</span>
        </div>

        <div class="stats-grid">
          <div class="stat-card positive" :class="{ 'is-empty': !hasResults }">
            <div class="stat-icon"><ThumbsUp :size="20" /></div>
            <div class="stat-info">
              <span class="stat-value">{{ hasResults ? statsSummary.positive : '—' }}</span>
              <span class="stat-label">非常满意</span>
            </div>
          </div>
          <div class="stat-card neutral" :class="{ 'is-empty': !hasResults }">
            <div class="stat-icon"><Minus :size="20" /></div>
            <div class="stat-info">
              <span class="stat-value">{{ hasResults ? statsSummary.neutral : '—' }}</span>
              <span class="stat-label">一般</span>
            </div>
          </div>
          <div class="stat-card negative" :class="{ 'is-empty': !hasResults }">
            <div class="stat-icon"><ThumbsDown :size="20" /></div>
            <div class="stat-info">
              <span class="stat-value">{{ hasResults ? statsSummary.negative : '—' }}</span>
              <span class="stat-label">不满意</span>
            </div>
          </div>
          <div class="stat-card total" :class="{ 'is-empty': !hasResults }">
            <div class="stat-icon"><FileText :size="20" /></div>
            <div class="stat-info">
              <span class="stat-value">{{ hasResults ? statsSummary.total : '—' }}</span>
              <span class="stat-label">总计</span>
            </div>
          </div>
        </div>
      </section>

      <!-- ========== 图表区 ========== -->
      <section class="section">
        <div class="section-header">
          <h2 class="section-title">
            <BarChart3 :size="16" />
            数据分析
          </h2>
        </div>

        <div class="charts-grid">
          <div class="chart-card" :class="{ 'is-empty': !hasResults }" @click="!hasResults && (showUploadModal = true)">
            <h3 class="card-title">情感分布</h3>
            <SentimentPieChart
              v-if="hasResults"
              :positive="statsSummary.positive"
              :neutral="statsSummary.neutral"
              :negative="statsSummary.negative"
            />
            <div v-else class="chart-placeholder">
              <div class="placeholder-circle"></div>
              <div class="placeholder-legend">
                <span class="legend-item"><span class="dot positive"></span>非常满意</span>
                <span class="legend-item"><span class="dot neutral"></span>一般</span>
                <span class="legend-item"><span class="dot negative"></span>不满意</span>
              </div>
            </div>
          </div>
          <div class="chart-card" :class="{ 'is-empty': !hasResults || keywordData.length === 0 }" @click="!hasResults && (showUploadModal = true)">
            <h3 class="card-title">关键词频率 TOP 10</h3>
            <KeywordBarChart v-if="hasResults && keywordData.length > 0" :keywords="keywordData" />
            <div v-else class="chart-placeholder bars">
              <div class="bar-placeholder" v-for="i in 5" :key="i">
                <span class="bar-label">—</span>
                <div class="bar-track"><div class="bar-fill" :style="{ width: (6 - i) * 15 + '%' }"></div></div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- ========== 关键词区 ========== -->
      <section class="section">
        <div class="section-header">
          <h2 class="section-title">
            <Tag :size="16" />
            热门关键词
          </h2>
        </div>

        <div class="keywords-card" :class="{ 'is-empty': !batchStats?.keyword_stats?.length }" @click="!hasResults && (showUploadModal = true)">
          <div v-if="batchStats?.keyword_stats?.length" class="keyword-cloud">
            <button
              v-for="(kw, index) in batchStats.keyword_stats.slice(0, 15)"
              :key="kw.keyword"
              :class="['keyword-tag', { highlight: index < 3 }]"
              @click="handleKeywordClick(kw.keyword)"
            >
              {{ kw.keyword }} <span class="count">×{{ kw.count }}</span>
            </button>
          </div>
          <div v-else class="keyword-cloud placeholder">
            <span class="keyword-tag placeholder">关键词</span>
            <span class="keyword-tag placeholder">关键词</span>
            <span class="keyword-tag placeholder highlight">关键词</span>
            <span class="keyword-tag placeholder">关键词</span>
            <span class="keyword-tag placeholder">关键词</span>
            <span class="keyword-tag placeholder">关键词</span>
            <span class="keyword-tag placeholder">关键词</span>
            <span class="keyword-tag placeholder highlight">关键词</span>
          </div>
        </div>
      </section>

      <!-- ========== 结果列表区 ========== -->
      <section v-if="results.length > 0" class="section">
        <div class="section-header">
          <h2 class="section-title">
            <span class="title-icon">📋</span>
            分析结果
          </h2>
          <span class="results-count">{{ results.length }} 条</span>
        </div>
        <div class="results-grid">
          <ResultCard
            v-for="(item, index) in results"
            :key="index"
            :result="item.result"
          />
        </div>
      </section>
    </main>

    <!-- ========== 弹窗 ========== -->
    <!-- 文件上传弹窗 -->
    <Transition name="modal">
      <FileUploadModal
        v-if="showUploadModal"
        @close="showUploadModal = false"
        @confirm="handleFileConfirm"
      />
    </Transition>

    <!-- 关键词评论弹窗 -->
    <Transition name="modal">
      <div v-if="showKeywordModal" class="modal-overlay" @click.self="closeKeywordModal">
        <div class="keyword-modal">
          <div class="modal-header">
            <h3>包含 "{{ selectedKeyword }}" 的评论</h3>
            <button class="close-btn" @click="closeKeywordModal">×</button>
          </div>
          <div class="modal-body">
            <div v-if="isLoadingKeyword" class="loading-state">
              <span class="spinner"></span> 加载中...
            </div>
            <div v-else-if="keywordComments.length === 0" class="empty-modal">
              暂无相关评论
            </div>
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
    </Transition>
  </div>
</template>

<style scoped>
/* ========== 布局 ========== */
.app-layout {
  display: flex;
  min-height: 100vh;
  background: var(--color-bg);
}

.main-content {
  flex: 1;
  margin-left: var(--sidebar-width);
  padding: 32px 40px;
  min-height: 100vh;
}

@media (max-width: 767px) {
  .main-content {
    margin-left: 0;
    padding: calc(var(--header-height) + 20px) 16px 20px;
  }
}

/* ========== 通用区块 ========== */
.section {
  margin-bottom: 24px;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 600;
  color: var(--color-text-primary);
  margin: 0;
}

.total-badge {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--color-text-secondary);
  background: var(--color-surface);
  padding: 4px 12px;
  border-radius: var(--radius-full);
  border: 1px solid var(--color-border);
}

.total-badge.empty {
  color: var(--color-text-tertiary);
}

/* ========== 统计卡片 ========== */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

@media (max-width: 1023px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 600px) {
  .stats-grid { grid-template-columns: 1fr; }
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: 20px;
  transition: all var(--transition-fast);
}

.stat-card:not(.is-empty):hover {
  border-color: var(--color-border-strong);
  transform: translateY(-2px);
}

.stat-card.is-empty {
  opacity: 0.6;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-card.positive .stat-icon {
  background: var(--color-positive-subtle);
  color: var(--color-positive-text);
}

.stat-card.neutral .stat-icon {
  background: var(--color-neutral-subtle);
  color: var(--color-neutral-text);
}

.stat-card.negative .stat-icon {
  background: var(--color-negative-subtle);
  color: var(--color-negative-text);
}

.stat-card.total .stat-icon {
  background: var(--color-primary-subtle);
  color: var(--color-primary);
}

.stat-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.stat-value {
  font-family: var(--font-mono);
  font-size: 28px;
  font-weight: 700;
  line-height: 1;
  color: var(--color-text-primary);
}

.stat-card:not(.is-empty).positive .stat-value { color: var(--color-positive-text); }
.stat-card:not(.is-empty).neutral .stat-value { color: var(--color-neutral-text); }
.stat-card:not(.is-empty).negative .stat-value { color: var(--color-negative-text); }
.stat-card:not(.is-empty).total .stat-value { color: var(--color-primary); }

.stat-card.is-empty .stat-value { color: var(--color-text-tertiary); }

.stat-label {
  font-size: 13px;
  color: var(--color-text-secondary);
}

/* ========== 图表网格 ========== */
.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

@media (max-width: 900px) {
  .charts-grid { grid-template-columns: 1fr; }
}

.chart-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: 20px;
  transition: all var(--transition-fast);
}

.chart-card.is-empty {
  opacity: 0.6;
  cursor: pointer;
}

.chart-card.is-empty:hover {
  opacity: 0.8;
  border-color: var(--color-primary);
}

.card-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--color-text-primary);
  margin: 0 0 16px 0;
}

/* ========== 图表占位符 ========== */
.chart-placeholder {
  height: 280px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.placeholder-circle {
  width: 160px;
  height: 160px;
  border-radius: 50%;
  background: conic-gradient(
    var(--color-positive-subtle) 0deg 120deg,
    var(--color-neutral-subtle) 120deg 240deg,
    var(--color-negative-subtle) 240deg 360deg
  );
  opacity: 0.5;
  position: relative;
}

.placeholder-circle::after {
  content: '';
  position: absolute;
  inset: 30%;
  background: var(--color-surface);
  border-radius: 50%;
}

.placeholder-legend {
  display: flex;
  gap: 20px;
  margin-top: 20px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--color-text-secondary);
}

.legend-item .dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.legend-item .dot.positive { background: var(--color-positive-subtle); }
.legend-item .dot.neutral { background: var(--color-neutral-subtle); }
.legend-item .dot.negative { background: var(--color-negative-subtle); }

.chart-placeholder.bars {
  height: 280px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 14px;
  padding: 20px 0;
}

.bar-placeholder {
  display: flex;
  align-items: center;
  gap: 12px;
}

.bar-placeholder .bar-label {
  width: 60px;
  font-size: 12px;
  color: var(--color-text-tertiary);
  text-align: right;
}

.bar-placeholder .bar-track {
  flex: 1;
  height: 24px;
  background: var(--color-bg);
  border-radius: var(--radius-sm);
  overflow: hidden;
}

.bar-placeholder .bar-fill {
  height: 100%;
  background: var(--color-primary-subtle);
  opacity: 0.5;
  border-radius: var(--radius-sm);
}

/* ========== 关键词卡片 ========== */
.keywords-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: 20px;
  transition: all var(--transition-fast);
}

.keywords-card.is-empty {
  opacity: 0.6;
  cursor: pointer;
}

.keywords-card.is-empty:hover {
  opacity: 0.8;
  border-color: var(--color-primary);
}

.keyword-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.keyword-cloud.placeholder {
  opacity: 0.7;
}

.keyword-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  background: var(--color-bg);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-full);
  font-size: 13px;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.keyword-tag:not(.placeholder):hover {
  background: var(--color-primary-subtle);
  border-color: var(--color-primary);
  color: var(--color-primary);
  transform: translateY(-1px);
}

.keyword-tag.highlight {
  background: var(--color-primary-subtle);
  border-color: rgba(59, 130, 246, 0.3);
  color: var(--color-primary);
}

.keyword-tag.placeholder {
  color: var(--color-text-tertiary);
  cursor: default;
}

.keyword-tag.placeholder.highlight {
  background: var(--color-primary-subtle);
  color: var(--color-primary);
  opacity: 0.7;
}

.keyword-tag .count {
  font-family: var(--font-mono);
  font-size: 11px;
  opacity: 0.7;
}

/* ========== 结果区 ========== */
.results-count {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--color-text-secondary);
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

@media (max-width: 700px) {
  .results-grid { grid-template-columns: 1fr; }
}

/* ========== 弹窗 ========== */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: var(--z-modal);
  padding: 20px;
}

.keyword-modal {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-xl);
  width: 100%;
  max-width: 560px;
  max-height: 75vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--color-border);
  flex-shrink: 0;
}

.modal-header h3 {
  font-size: 15px;
  font-weight: 600;
  color: var(--color-text-primary);
  margin: 0;
}

.close-btn {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: none;
  color: var(--color-text-secondary);
  font-size: 22px;
  cursor: pointer;
  border-radius: var(--radius-sm);
  transition: all 0.15s ease;
}

.close-btn:hover {
  background: var(--color-surface-hover);
  color: var(--color-text-primary);
}

.modal-body {
  padding: 16px 20px;
  overflow-y: auto;
  flex: 1;
}

.loading-state {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  padding: 40px;
  color: var(--color-text-secondary);
}

.empty-modal {
  text-align: center;
  padding: 40px;
  color: var(--color-text-tertiary);
}

.comments-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.comment-item {
  background: var(--color-bg);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 14px;
}

.comment-text {
  font-size: 14px;
  line-height: 1.6;
  color: var(--color-text-primary);
  margin: 0 0 10px 0;
}

.comment-meta {
  display: flex;
  justify-content: flex-end;
}

.sentiment-badge {
  padding: 4px 10px;
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 600;
}

.sentiment-badge.positive {
  background: var(--color-positive-subtle);
  color: var(--color-positive-text);
}

.sentiment-badge.neutral {
  background: var(--color-neutral-subtle);
  color: var(--color-neutral-text);
}

.sentiment-badge.negative {
  background: var(--color-negative-subtle);
  color: var(--color-negative-text);
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid var(--color-border);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* ========== 动画 ========== */
@keyframes spin {
  to { transform: rotate(360deg); }
}

.modal-enter-active,
.modal-leave-active {
  transition: all 0.25s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
</style>
