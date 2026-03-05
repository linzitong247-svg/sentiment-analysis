# 评论情感分析系统

基于 FastAPI + Vue + DeepSeek AI 的实时情感分析应用

## 📸 项目演示

![数据分析](./demo-analysis.gif)

![数据提取](./demo-upload.gif)

## 🎯 项目简介

这是一个电商评论情感分析系统，用户输入评论内容后，系统通过 DeepSeek AI 分析评论的情感倾向（非常满意/一般/不满意），并提取关键信息，同时提供统计图表展示。

## 功能特性

### V1 基础功能
- ✅ **实时情感分析**：基于 DeepSeek AI 的智能分析
- ✅ **多评论批量处理**：支持一次性分析多条评论
- ✅ **统计图表**：可视化展示情感分布
- ✅ **历史记录**：自动保存分析结果
- ✅ **响应式设计**：适配桌面和移动端

### V2 新增功能
- ✅ **文件批量导入**：支持 Excel/CSV/TXT 文件上传，自动识别评论列
- ✅ **异步任务处理**：非阻塞分析，支持大容量评论处理
- ✅ **WebSocket 实时进度**：分析进度实时推送
- ✅ **结果导出**：支持导出为 Excel/CSV/PDF 格式
- ✅ **并发控制**：最大 10 个并发任务，60秒超时保护
- ✅ **临时文件管理**：10分钟自动清理过期文件

### V3 视觉重构
- 🎨 **深色 Dashboard**：专业级深色模式界面
- 📊 **ECharts 图表**：情感分布环形图 + 关键词频率柱状图
- 🎯 **Lucide 图标**：现代简洁的图标系统
- 🎬 **动画效果**：卡片入场动画 + 过渡效果
- 📱 **响应式布局**：侧边栏 + 主内容区，完美适配移动端

## 技术栈

### 后端
- **FastAPI**：高性能 Python Web 框架
- **Pydantic V2**：数据验证
- **httpx**：异步 HTTP 客户端
- **pandas**：数据处理
- **openpyxl**：Excel 文件处理
- **reportlab**：PDF 生成
- **WebSocket**：实时通信

### 前端
- **Vue 3**：渐进式前端框架
- **Vite**：下一代前端构建工具
- **axios**：HTTP 客户端
- **ECharts**：数据可视化图表库 (V3)
- **Lucide Vue Next**：图标库 (V3)

### AI
- **DeepSeek API**：情感分析和关键词提取

## 项目结构

```
sentiment-analysis/
├── backend/                    # 后端代码
│   ├── main.py                 # FastAPI 主文件
│   ├── config.py               # 配置常量
│   ├── models/
│   │   ├── schemas.py          # API 数据模型
│   │   └── task.py             # 任务状态模型
│   ├── api/
│   │   ├── analyze.py          # 分析接口（同步+异步）
│   │   ├── upload.py           # 文件上传接口
│   │   ├── export.py           # 导出接口
│   │   └── websocket.py        # WebSocket 进度接口
│   ├── services/
│   │   ├── analyzer.py         # 情感分析服务
│   │   ├── file_parser.py      # 文件解析服务
│   │   ├── task_manager.py     # 任务管理器
│   │   ├── broadcaster.py      # WebSocket 广播器
│   │   ├── exporter.py         # 导出服务
│   │   └── temp_storage.py     # 临时文件管理
│   ├── temp/                   # 临时文件目录
│   │   ├── uploads/            # 上传文件
│   │   └── exports/            # 导出文件
│   └── requirements.txt        # Python 依赖
│
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── components/
│   │   │   ├── AppSidebar.vue        # 侧边栏组件 (V3)
│   │   │   ├── MobileHeader.vue      # 移动端头部 (V3)
│   │   │   ├── ResultCard.vue        # 结果展示组件
│   │   │   ├── FileUploadModal.vue   # 文件上传弹窗 (V2)
│   │   │   ├── TaskProgress.vue      # 任务进度组件 (V2)
│   │   │   ├── charts/
│   │   │   │   ├── SentimentPieChart.vue   # 情感饼图 (V3)
│   │   │   │   └── KeywordBarChart.vue     # 关键词柱图 (V3)
│   │   ├── composables/
│   │   │   ├── useWebSocket.js       # WebSocket 封装 (V2)
│   │   │   └── useECharts.js         # ECharts 封装 (V3)
│   │   ├── api/
│   │   │   └── client.js             # API 封装
│   │   ├── App.vue
│   │   ├── main.js
│   │   └── style.css                # 设计令牌系统 (V3)
│   ├── package.json
│   └── vite.config.js
│
├── CHANGELOG.md                # 更新日志
└── README.md
```

## 快速开始

### 环境要求

- Python 3.10+
- Node.js 16+
- DeepSeek API Key

### 后端安装

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 设置环境变量（Windows）
set DEEPSEEK_API_KEY=your-api-key-here

# 启动后端服务（开发模式，支持热重载）
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

后端服务将在 `http://localhost:8000` 启动

### 前端安装

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务默认在 `http://localhost:5173` 启动

> **注意**：如果 5173 端口被占用，Vite 会自动尝试 5174、5175 等端口，请查看终端输出确认实际端口。

### 访问应用

浏览器打开：`http://localhost:5173`（或终端显示的实际端口）

## API 接口

### V1 接口

#### 分析评论（同步）

**请求**
```http
POST /api/analyze
Content-Type: application/json

{
  "comments": ["产品质量很好，物流很快！"]
}
```

**响应**
```json
{
  "analysis_id": "analysis_20260305_001",
  "total_count": 1,
  "results": [
    {
      "comment": "产品质量很好，物流很快！",
      "sentiment": "非常满意",
      "keywords": ["质量", "物流"]
    }
  ],
  "status": "completed"
}
```

#### 获取统计报告

**请求**
```http
GET /api/stats/{analysis_id}
```

**响应**
```json
{
  "analysis_id": "analysis_20260305_001",
  "sentiment_stats": [
    {"sentiment": "非常满意", "count": 1, "percentage": 100.0}
  ],
  "keyword_stats": [
    {"keyword": "质量", "count": 1, "percentage": 100.0}
  ]
}
```

### V2 新增接口

#### 上传文件

**请求**
```http
POST /api/upload
Content-Type: multipart/form-data

file: comments.xlsx
```

**响应**
```json
{
  "file_id": "abc123",
  "filename": "comments.xlsx",
  "comment_count": 100,
  "column_name": "评论",
  "preview": ["评论1", "评论2", "评论3", "评论4", "评论5"]
}
```

#### 异步分析

**请求**
```http
POST /api/analyze-async
Content-Type: application/json

{
  "file_id": "abc123"
}
// 或
{
  "comments": ["评论1", "评论2"]
}
```

**响应**
```json
{
  "task_id": "task_20260305_001",
  "status": "pending",
  "total_items": 100
}
```

#### 查询任务状态

**请求**
```http
GET /api/task/{task_id}
```

**响应**
```json
{
  "task_id": "task_20260305_001",
  "status": "processing",
  "progress": 50,
  "current_item": 50,
  "total_items": 100,
  "result_id": null
}
```

#### WebSocket 进度推送

**连接**
```
ws://localhost:8000/ws/progress/{task_id}
```

**消息类型**
```json
// 进度更新
{"type": "progress", "task_id": "xxx", "current": 50, "total": 100, "percent": 50}

// 任务完成
{"type": "completed", "task_id": "xxx", "result_id": "analysis_xxx"}

// 错误
{"type": "error", "task_id": "xxx", "message": "错误信息"}
```

#### 导出结果

**请求**
```http
GET /api/export/{analysis_id}?format=xlsx
```

**支持的格式**
- `xlsx` - Excel 格式（默认）
- `csv` - CSV 格式
- `pdf` - PDF 报告

**响应**
文件下载，Content-Disposition 设置文件名

更多接口请查看：`http://localhost:8000/docs`

## 使用说明

### 基础使用
1. 在输入框中输入评论内容
2. 点击"分析"按钮
3. 查看分析结果（情感倾向 + 关键词）
4. 查看统计图表了解整体分布

### V2 高级使用
1. 上传 Excel/CSV/TXT 文件批量导入评论
2. 使用异步分析处理大量评论
3. 通过 WebSocket 监控分析进度
4. 导出分析结果为 Excel/PDF 报告

## 配置说明

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| MAX_TASK_TIMEOUT | 60 | 任务超时时间（秒） |
| MAX_CONCURRENT_TASKS | 10 | 最大并发任务数 |
| TEMP_FILE_RETENTION | 600 | 临时文件保留时间（秒） |
| MAX_FILE_SIZE | 10MB | 最大上传文件大小 |

## 部署说明

### Docker 部署（推荐）

```bash
# 构建并启动
docker-compose up -d
```

### 手动部署

1. **后端部署**：使用 uvicorn 或 gunicorn
2. **前端部署**：构建静态文件后使用 Nginx 托管

## 技术亮点

- **异步处理**：使用 httpx 异步调用 AI API
- **数据验证**：Pydantic V2 自动验证请求参数
- **组件化设计**：Vue 组件可复用
- **错误处理**：完善的异常处理机制
- **实时通信**：WebSocket 进度推送
- **文件处理**：支持多种格式自动识别

## 更新日志

### V3.0 (2026-03-05)

**🎨 前端视觉重构**
- 深色模式 Dashboard 风格（仅深色，无切换）
- ECharts 数据可视化（情感分布饼图 + 关键词柱状图）
- Lucide Icons 替代 emoji
- 侧边栏 + 主内容区布局
- CSS 变量设计令牌系统
- Google Fonts (DM Sans + Noto Sans SC + JetBrains Mono)
- 空状态占位设计
- 响应式移动端适配

### V2.0 (2026-03-05)

**📦 后端新增**
- 文件批量导入（支持 Excel/CSV/TXT 格式）
- 异步任务处理（非阻塞分析）
- WebSocket 实时进度推送
- 结果导出（Excel/CSV/PDF）
- 关键词查询评论 API
- 并发控制和超时保护
- 临时文件自动清理

**前端新增**
- 文件上传弹窗（拖拽上传）
- 实时进度条显示
- 批量分析结果统计卡片
- 高频关键词点击查看相关评论
- 导出功能按钮

**Bug 修复**
- 修复 analyzer.py 列表修改 bug

### V1.0 (2025-01-15)
- 初始版本
- 基础情感分析功能
- Vue 前端界面

## 开发计划

- [x] ~~前端适配 V2 接口~~
- [ ] 支持更多语言（英文、日文等）
- [ ] 添加用户认证
- [ ] 数据库持久化存储

## 常见问题

### Q: 后端启动失败？

A: 检查是否设置了 `DEEPSEEK_API_KEY` 环境变量

### Q: 前端无法连接后端？

A: 检查后端是否启动，以及 CORS 配置是否正确

### Q: 分析结果不准确？

A: 可以调整 `services/analyzer.py` 中的提示词模板

### Q: 文件上传失败？

A: 检查文件格式（仅支持 .xlsx/.csv/.txt）和文件大小（最大 10MB）

### Q: WebSocket 连接断开？

A: 检查网络连接，WebSocket 会在任务完成或出错时自动关闭

## 许可证

MIT License

## 联系方式

- GitHub: [@linzitong247-svg](https://github.com/linzitong247-svg)
- Email: linzitong247@gmail.com
