# 📋 更新日志

所有重要的更改都将记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

---

## 🎨 [3.0.0] - 2026-03-05

### ✨ 前端视觉重构

**🎨 视觉方向**
- 🌙 深色模式 Dashboard 风格（仅深色，无切换）
- 🔤 字体：DM Sans + Noto Sans SC + JetBrains Mono
- 🎯 图标：Lucide Icons 替代 emoji
- 📊 图表：ECharts 数据可视化
- 🎬 动画：过渡动画 + 入场效果

**🎨 设计令牌系统**
```css
/* 背景层级 */
--color-bg:               #0f1419;
--color-surface:          #1e2329;
--color-sidebar:          #161b22;

/* 情感色 */
--color-positive:         #10b981;  /* 正面 - 绿 */
--color-neutral:          #f59e0b;  /* 中性 - 橙 */
--color-negative:         #ef4444;  /* 负面 - 红 */
```

**📁 新建文件**
| 文件 | 用途 |
|------|------|
| `AppSidebar.vue` | 左侧导航栏（Logo + 操作栏 + 导出栏） |
| `MobileHeader.vue` | 移动端顶部导航 |
| `charts/SentimentPieChart.vue` | ECharts 环形图 - 情感分布 |
| `charts/KeywordBarChart.vue` | ECharts 横向柱状图 - 关键词频率 |
| `composables/useECharts.js` | ECharts 生命周期管理 composable |

**🗑️ 删除文件**
| 文件 | 原因 |
|------|------|
| `StatsChart.vue` | 被 ECharts 组件替代 |
| `StatCard.vue` | 集成到 App.vue |
| `CommentInput.vue` | 用户要求删除，仅保留文件上传 |

**✏️ 修改文件**
| 文件 | 变更内容 |
|------|----------|
| `style.css` | 完全重写为 CSS 变量设计令牌系统 |
| `index.html` | 添加 Google Fonts，更新 lang/title |
| `App.vue` | 侧边栏+主内容区布局，集成图表，空状态设计 |
| `ResultCard.vue` | 深色主题样式适配 |
| `FileUploadModal.vue` | 深色主题样式适配 |
| `TaskProgress.vue` | 深色主题样式适配 |

**🎯 布局结构**
```
┌─────────────────────────────────────────────────────┐
│                    MobileHeader                      │ ← 仅移动端显示
├────────────┬────────────────────────────────────────┤
│            │                                        │
│  Sidebar   │              Main Content              │
│  (260px)   │                                        │
│            │  ┌─────────────────────────────────┐  │
│  ┌──────┐  │  │  Stats Cards (4x)               │  │
│  │ Logo │  │  │  非常满意 | 一般 | 不满意 | 总计 │  │
│  └──────┘  │  └─────────────────────────────────┘  │
│            │                                        │
│  操作栏    │  ┌─────────────┬───────────────────┐  │
│  - 上传    │  │ 饼图        │ 柱状图            │  │
│            │  │ 情感分布    │ 关键词频率        │  │
│  导出栏    │  └─────────────┴───────────────────┘  │
│  - 格式    │                                        │
│  - 导出    │  ┌─────────────────────────────────┐  │
│            │  │  热门关键词标签                  │  │
│            │  └─────────────────────────────────┘  │
└────────────┴────────────────────────────────────────┘
```

**📦 依赖安装**
```bash
npm install echarts lucide-vue-next
```

**📱 响应式断点**
| 断点 | 布局 |
|------|------|
| >= 768px | 侧边栏 + 主内容区 |
| < 768px | 隐藏侧边栏，显示 MobileHeader |

---

## 📦 [2.0.0] - 2026-03-05

### ✨ 新增功能

#### 🔧 后端
- 📁 **文件上传接口** `POST /api/upload`
  - 支持 Excel (.xlsx)、CSV、TXT 格式
  - 自动识别评论列
  - 最大文件大小 10MB
  - 返回文件预览（前5条评论）

- ⚡ **异步分析接口** `POST /api/analyze-async`
  - 支持大容量评论非阻塞处理
  - 支持通过 file_id 或 comments 列表分析
  - 返回 task_id 用于进度跟踪

- 📊 **任务状态查询** `GET /api/task/{task_id}`
  - 实时查询任务进度和状态
  - 返回当前处理项和总项数

- 🔌 **WebSocket 进度推送** `WS /ws/progress/{task_id}`
  - 实时推送分析进度
  - 任务完成自动通知
  - 错误信息即时反馈

- 📤 **结果导出接口** `GET /api/export/{analysis_id}`
  - 支持 Excel (.xlsx) 导出
  - 支持 CSV 导出
  - 支持 PDF 报告导出

- 🔍 **关键词评论查询** `GET /api/analysis/{analysis_id}/keyword/{keyword}`
  - 根据关键词筛选相关评论
  - 返回评论内容及情感标签

- 🛡️ **并发控制**
  - 最大 10 个并发任务
  - 60秒任务超时保护

- 🧹 **临时文件管理**
  - 10分钟自动清理过期文件
  - 独立的上传/导出目录

#### 💻 前端
- 📤 **文件上传弹窗** `FileUploadModal.vue`
  - 支持拖拽上传
  - 文件格式验证
  - 上传预览功能

- 📊 **任务进度组件** `TaskProgress.vue`
  - 实时进度条
  - 状态文字提示
  - 完成后自动触发回调

- 📤 **导出按钮组件** `ExportButton.vue`
  - 格式选择下拉框
  - 一键下载导出文件

- 📈 **批量分析结果展示**
  - 情感分布统计卡片
  - 高频关键词展示
  - 关键词点击查看相关评论弹窗

- 🔌 **WebSocket 封装** `useWebSocket.js`
  - 自动连接/断开
  - 消息类型处理
  - 响应式状态更新

### 🐛 修复
- 修复 `analyzer.py` 中迭代时修改列表的 bug

### 🔄 变更
- 后端启动命令支持热重载 `--reload`
- 优化前端结果展示逻辑，区分单条和批量分析

---

## 🎉 [1.0.0] - 2025-01-15

### ✨ 新增功能
- 🤖 基于 DeepSeek AI 的情感分析
- 📝 多评论批量处理
- 📊 统计图表可视化
- 💾 分析历史记录
- 📱 响应式前端界面

### 🔧 技术栈
- 后端：FastAPI + Pydantic + httpx
- 前端：Vue 3 + Vite + axios
- AI：DeepSeek API

---

## 📖 版本说明

| 版本 | 说明 |
|------|------|
| **[3.0.0]** | 前端视觉重构，深色 Dashboard 风格，ECharts 图表 |
| **[2.0.0]** | 重大更新，新增文件导入/导出、异步处理、实时进度 |
| **[1.0.0]** | 初始发布版本 |
