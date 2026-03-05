<template>
  <div class="task-progress-card">
    <div class="progress-header">
      <span class="status-text">
        <Loader v-if="status === 'processing'" :size="16" class="spinning" />
        <CheckCircle v-else-if="status === 'completed'" :size="16" class="success" />
        <XCircle v-else-if="status === 'failed'" :size="16" class="error" />
        <Clock v-else :size="16" />
        {{ statusText }}
      </span>
      <span class="progress-count">
        {{ progress.current }} / {{ progress.total }}
      </span>
    </div>

    <div class="progress-bar-wrapper">
      <div class="progress-bar">
        <div
          class="progress-fill"
          :style="{ width: progress.percent + '%' }"
          :class="{ shimmer: status === 'processing' }"
        ></div>
      </div>
      <span class="progress-percent">{{ progress.percent }}%</span>
    </div>

    <div v-if="status === 'completed'" class="status-message success">
      <CheckCircle :size="16" />
      <span>分析完成！</span>
    </div>

    <div v-if="status === 'failed'" class="status-message error">
      <XCircle :size="16" />
      <span>分析失败: {{ error }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed, watch, onMounted } from 'vue'
import { Loader, CheckCircle, XCircle, Clock } from 'lucide-vue-next'
import { useWebSocket } from '../composables/useWebSocket'

const props = defineProps({
  taskId: {
    type: String,
    required: true
  }
})

const emit = defineEmits(['completed', 'failed'])

const { progress, status, resultId, error, connect } = useWebSocket(props.taskId)

onMounted(() => {
  connect()
})

const statusText = computed(() => {
  switch (status.value) {
    case 'pending': return '等待中...'
    case 'processing': return '正在分析...'
    case 'completed': return '已完成'
    case 'failed': return '失败'
    default: return '未知状态'
  }
})

watch(status, (newStatus) => {
  if (newStatus === 'completed' && resultId.value) {
    emit('completed', resultId.value)
  } else if (newStatus === 'failed') {
    emit('failed', error.value)
  }
})
</script>

<style scoped>
.task-progress-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: 20px 24px;
  margin-bottom: 24px;
  animation: fadeUp 0.4s var(--transition-spring) both;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.status-text {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
  font-size: 14px;
  color: var(--color-text-primary);
}

.status-text .success { color: var(--color-positive); }
.status-text .error { color: var(--color-negative); }
.status-text .spinning {
  color: var(--color-primary);
  animation: spin 1s linear infinite;
}

.progress-count {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--color-text-secondary);
}

.progress-bar-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
}

.progress-bar {
  flex: 1;
  height: 8px;
  background: var(--color-surface-elevated);
  border-radius: 99px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-primary), #60a5fa);
  border-radius: 99px;
  transition: width 0.4s var(--transition-spring);
}

.progress-fill.shimmer {
  background: linear-gradient(
    90deg,
    var(--color-primary) 0%,
    #60a5fa 50%,
    var(--color-primary) 100%
  );
  background-size: 200% 100%;
  animation: shimmer 2s linear infinite;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.progress-percent {
  font-family: var(--font-mono);
  font-size: 13px;
  font-weight: 600;
  color: var(--color-primary);
  min-width: 45px;
  text-align: right;
}

.status-message {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 16px;
  padding: 12px 16px;
  border-radius: var(--radius-md);
  font-size: 14px;
}

.status-message.success {
  background: var(--color-positive-subtle);
  color: var(--color-positive-text);
}

.status-message.error {
  background: var(--color-negative-subtle);
  color: var(--color-negative-text);
}

@keyframes fadeUp {
  from { opacity: 0; transform: translateY(16px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
