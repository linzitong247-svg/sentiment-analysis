<template>
  <header class="mobile-header">
    <button class="menu-btn" @click="$emit('toggle-menu')">
      <Menu :size="20" />
    </button>
    <div class="header-title">
      <Eye :size="18" />
      <span>评论透视器</span>
    </div>
    <div class="header-spacer"></div>
  </header>
</template>

<script setup>
import { Menu, Eye } from 'lucide-vue-next'

defineEmits(['toggle-menu'])
</script>

<style scoped>
.mobile-header {
  display: none;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: var(--header-height);
  background: var(--color-sidebar);
  border-bottom: 1px solid var(--color-border);
  padding: 0 16px;
  align-items: center;
  justify-content: space-between;
  z-index: var(--z-header);
}

.menu-btn {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.menu-btn:hover {
  background: var(--color-surface-hover);
  color: var(--color-text-primary);
}

.header-title {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--color-text-primary);
  font-family: var(--font-heading);
  font-size: 15px;
  font-weight: 600;
}

.header-spacer {
  width: 40px;
}

@media (max-width: 767px) {
  .mobile-header {
    display: flex;
  }
}
</style>
