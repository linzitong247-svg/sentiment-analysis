<template>
  <div class="task-progress-container">
    <div class="progress-header">
      <span class="status-text">
        {{ statusText }}
      </span>
      <span class="progress-count">
        {{ progress.current }} / {{ progress.total }}
      </span>
    </div>

    <!-- 进度条 -->
    <div class="progress-bar-wrapper">
      <div class="progress-bar">
        <div
          class="progress-fill"
          :style="{ width: progress.percent + '%' }"
        ></div>
      </div>
      <span class="progress-percent">{{ progress.percent }}%</span>
    </div>

    <!-- 状态信息 -->
    <div v-if="status === 'completed'" class="status-completed">
      <span class="success-icon">✓</span>
      <span>分析完成!</span>
    </div>

    <div v-if="status === 'failed'" class="status-failed">
      <span class="error-icon">✗</span>
      <span>分析失败: {{ error }}</span>
    </div>

    <div v-if="status === 'processing'" class="status-processing">
      <span class="processing-icon">⏳</span>
      <span>正在分析中...</span>
    </div>
  </div>
</template>

<script setup>
import { computed, watch, onMounted } from 'vue'
import { useWebSocket } from '../composables/useWebSocket'

const props = defineProps({
  taskId: {
    type: String,
    required: true
  }
})

const emit = defineEmits(['completed', 'failed'])

const { progress, status, resultId, error, connect } = useWebSocket(props.taskId)

// 组件挂载时建立 WebSocket 连接
onMounted(() => {
  connect()
})

// 计算状态文本
const statusText = computed(() => {
  switch (status.value) {
    case 'pending': return '等待中...'
    case 'processing': return '分析中...'
    case 'completed': return '已完成'
    case 'failed': return '失败'
    default: return '未知状态'
  }
})

// 监听任务状态变化
watch(status, (newStatus) => {
  if (newStatus === 'completed' && resultId.value) {
    emit('completed', resultId.value)
  } else if (newStatus === 'failed') {
    emit('failed', error.value)
  }
})

</script>

<style scoped>
.task-progress-container {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 20px;
  margin: 16px 0;
}
.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.status-text {
  font-weight: bold;
  color: #333;
}
.progress-count {
  color: #666;
  font-size: 14px;
}
.progress-bar-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
}
.progress-bar{
  flex: 1;
  height: 8px;
  background: #e0e0e0;
  border-radius: 4px;
  overflow: hidden;
}
.progress-fill{
  height: 100%;
  background: linear-gradient(90deg, #4a90d2, #67b26f);
  transition: width 0.3s ease;
}
.progress-percent{
  font-size: 14px;
  font-weight: bold;
  color: #4a90d2;
  min-width: 45px;
  text-align: right;
}
.status-completed{
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
  padding: 12px;
  background: #e8f5e9;
  border-radius: 4px;
  color: #2e7d32;
}
.success-icon{
  font-size: 18px;
}
.status-failed{
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
  padding: 12px;
  background: #ffebee;
  border-radius: 4px;
  color: #c62828;
}
.error-icon{
  font-size: 18px;
}
.status-processing{
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
  padding: 12px;
  background: #e3f2fd;
  border-radius: 4px;
  color: #1565c0;
}
.processing-icon{
  font-size: 18px;
  animation: spin 1s linear infinite;
}
@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
