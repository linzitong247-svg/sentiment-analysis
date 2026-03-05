<template>
  <aside class="sidebar">
    <!-- Logo -->
    <div class="sidebar-brand">
      <div class="logo">
        <Eye :size="20" />
      </div>
      <div class="brand-text">
        <h1>评论透视器</h1>
        <span class="subtitle">洞察舆情 智见未来</span>
      </div>
    </div>

    <!-- 操作栏 -->
    <div class="sidebar-section">
      <div class="section-title">操作栏</div>
      <button class="sidebar-btn primary" @click="$emit('upload')">
        <Upload :size="16" />
        上传文件
      </button>
    </div>

    <!-- 导出栏 -->
    <div class="sidebar-section">
      <div class="section-title">导出栏</div>
      <div class="format-options">
        <button
          v-for="format in formats"
          :key="format.value"
          :class="['format-btn', { active: selectedFormat === format.value }]"
          @click="selectedFormat = format.value; $emit('format-change', format.value)"
        >
          <component :is="format.icon" :size="14" />
          {{ format.label }}
        </button>
      </div>
      <button class="sidebar-btn export-btn" @click="$emit('export')">
        <Download :size="16" />
        导出报告
      </button>
    </div>
  </aside>
</template>

<script setup>
import { ref } from 'vue'
import { Eye, Upload, Download, FileSpreadsheet, FileType, FileText } from 'lucide-vue-next'

defineEmits(['upload', 'export', 'format-change'])

const selectedFormat = ref('xlsx')

const formats = [
  { value: 'xlsx', label: 'Excel', icon: FileSpreadsheet },
  { value: 'csv', label: 'CSV', icon: FileText },
  { value: 'pdf', label: 'PDF', icon: FileType }
]
</script>

<style scoped>
.sidebar {
  width: var(--sidebar-width);
  min-height: 100vh;
  background: var(--color-sidebar);
  border-right: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  position: fixed;
  left: 0;
  top: 0;
  z-index: var(--z-sidebar);
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 24px 20px;
  border-bottom: 1px solid var(--color-border);
}

.logo {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, var(--color-primary), #60a5fa);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.brand-text h1 {
  font-family: var(--font-heading);
  font-size: 15px;
  font-weight: 700;
  color: var(--color-text-primary);
  line-height: 1.3;
  margin: 0;
}

.brand-text .subtitle {
  font-size: 11px;
  color: var(--color-text-secondary);
  display: block;
  margin-top: 2px;
  letter-spacing: 0.5px;
}

.sidebar-section {
  padding: 20px;
  border-bottom: 1px solid var(--color-border);
}

.section-title {
  font-size: 11px;
  font-weight: 600;
  color: var(--color-text-tertiary);
  text-transform: uppercase;
  letter-spacing: 0.8px;
  margin-bottom: 14px;
}

.sidebar-btn {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 12px 14px;
  background: transparent;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-text-secondary);
  font-family: var(--font-body);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.sidebar-btn:hover {
  background: var(--color-surface-hover);
  border-color: var(--color-border-strong);
  color: var(--color-text-primary);
}

.sidebar-btn.primary {
  background: var(--color-primary);
  border-color: var(--color-primary);
  color: #fff;
}

.sidebar-btn.primary:hover {
  background: var(--color-primary-hover);
  border-color: var(--color-primary-hover);
}

.format-options {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 14px;
}

.format-btn {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 10px 14px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-text-secondary);
  font-family: var(--font-body);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.format-btn:hover {
  background: var(--color-surface-hover);
  color: var(--color-text-primary);
}

.format-btn.active {
  background: var(--color-primary-subtle);
  border-color: var(--color-primary);
  color: var(--color-primary);
}

.export-btn {
  margin-top: 0;
}

/* Mobile: hide sidebar */
@media (max-width: 767px) {
  .sidebar {
    display: none;
  }
}
</style>
