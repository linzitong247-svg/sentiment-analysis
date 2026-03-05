<template>
  <div :class="['result-card', sentimentClass(result.sentiment)]">
    <div class="comment-content">
      {{ result.comment }}
    </div>

    <div class="result-meta">
      <span :class="['sentiment-badge', sentimentClass(result.sentiment)]">
        <component :is="sentimentIcon" :size="12" />
        {{ result.sentiment }}
      </span>

      <div v-if="result.keywords && result.keywords.length > 0" class="keywords">
        <span
          v-for="(keyword, index) in result.keywords.slice(0, 5)"
          :key="index"
          class="keyword-tag"
        >
          {{ keyword }}
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { ThumbsUp, Minus, ThumbsDown } from 'lucide-vue-next'

const props = defineProps({
  result: {
    type: Object,
    required: true
  }
})

const sentimentClass = (sentiment) => {
  const map = {
    '非常满意': 'positive',
    '一般': 'neutral',
    '不满意': 'negative'
  }
  return map[sentiment] || 'neutral'
}

const sentimentIcon = computed(() => {
  const map = {
    'positive': ThumbsUp,
    'neutral': Minus,
    'negative': ThumbsDown
  }
  return map[sentimentClass(props.result.sentiment)] || Minus
})
</script>

<style scoped>
.result-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: 20px;
  border-left: 4px solid var(--color-positive);
  transition: all var(--transition-base);
}

.result-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
  border-color: var(--color-border-strong);
}

.result-card.positive { border-left-color: var(--color-positive); }
.result-card.neutral { border-left-color: var(--color-neutral); }
.result-card.negative { border-left-color: var(--color-negative); }

.comment-content {
  font-size: 14px;
  line-height: 1.7;
  color: var(--color-text-primary);
  margin-bottom: 14px;
  padding: 12px;
  background: var(--color-bg);
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border);
}

.result-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
}

.sentiment-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 12px;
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

.keywords {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.keyword-tag {
  padding: 3px 10px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 500;
  background: var(--color-surface-elevated);
  color: var(--color-text-secondary);
  border: 1px solid var(--color-border);
  transition: all var(--transition-fast);
  cursor: pointer;
}

.keyword-tag:hover {
  background: var(--color-primary-subtle);
  color: var(--color-primary);
  border-color: var(--color-primary);
}
</style>
