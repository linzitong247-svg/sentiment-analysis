# 更新日志 (Changelog)

所有重要的更改都将记录在此文件中。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

---

## [2.0.0] - 2026-03-05

### 新增功能 (Added)

#### 后端
- **文件上传接口** `POST /api/upload`
  - 支持 Excel (.xlsx)、CSV、TXT 格式
  - 自动识别评论列
  - 最大文件大小 10MB
  - 返回文件预览（前5条评论）

- **异步分析接口** `POST /api/analyze-async`
  - 支持大容量评论非阻塞处理
  - 支持通过 file_id 或 comments 列表分析
  - 返回 task_id 用于进度跟踪

- **任务状态查询** `GET /api/task/{task_id}`
  - 实时查询任务进度和状态
  - 返回当前处理项和总项数

- **WebSocket 进度推送** `WS /ws/progress/{task_id}`
  - 实时推送分析进度
  - 任务完成自动通知
  - 错误信息即时反馈

- **结果导出接口** `GET /api/export/{analysis_id}`
  - 支持 Excel (.xlsx) 导出
  - 支持 CSV 导出
  - 支持 PDF 报告导出

- **关键词评论查询** `GET /api/analysis/{analysis_id}/keyword/{keyword}`
  - 根据关键词筛选相关评论
  - 返回评论内容及情感标签

- **并发控制**
  - 最大 10 个并发任务
  - 60秒任务超时保护

- **临时文件管理**
  - 10分钟自动清理过期文件
  - 独立的上传/导出目录

#### 前端
- **文件上传弹窗** `FileUploadModal.vue`
  - 支持拖拽上传
  - 文件格式验证
  - 上传预览功能

- **任务进度组件** `TaskProgress.vue`
  - 实时进度条
  - 状态文字提示
  - 完成后自动触发回调

- **导出按钮组件** `ExportButton.vue`
  - 格式选择下拉框
  - 一键下载导出文件

- **批量分析结果展示**
  - 情感分布统计卡片
  - 高频关键词展示
  - 关键词点击查看相关评论弹窗

- **WebSocket 封装** `useWebSocket.js`
  - 自动连接/断开
  - 消息类型处理
  - 响应式状态更新

### 修复 (Fixed)
- 修复 `analyzer.py` 中迭代时修改列表的 bug

### 变更 (Changed)
- 后端启动命令支持热重载 `--reload`
- 优化前端结果展示逻辑，区分单条和批量分析

---

## [1.0.0] - 2025-01-15

### 新增功能 (Added)
- 基于 DeepSeek AI 的情感分析
- 多评论批量处理
- 统计图表可视化
- 分析历史记录
- 响应式前端界面

### 技术栈
- 后端：FastAPI + Pydantic + httpx
- 前端：Vue 3 + Vite + axios
- AI：DeepSeek API

---

## 版本说明

- **[2.0.0]**: 重大更新，新增文件导入/导出、异步处理、实时进度
- **[1.0.0]**: 初始发布版本
