# 评论情感分析系统

基于 FastAPI + Vue + DeepSeek AI 的实时情感分析应用

## 项目简介

这是一个电商评论情感分析系统，用户输入评论内容后，系统通过 DeepSeek AI 分析评论的情感倾向（非常满意/一般/不满意），并提取关键信息，同时提供统计图表展示。

## 功能特性

- ✅ **实时情感分析**：基于 DeepSeek AI 的智能分析
- ✅ **多评论批量处理**：支持一次性分析多条评论
- ✅ **统计图表**：可视化展示情感分布
- ✅ **历史记录**：自动保存分析结果到数据库
- ✅ **响应式设计**：适配桌面和移动端

## 技术栈

### 后端
- **FastAPI**：高性能 Python Web 框架
- **Pydantic**：数据验证
- **httpx**：异步 HTTP 客户端
- **SQLite**：轻量级数据库

### 前端
- **Vue 3**：渐进式前端框架
- **Vite**：下一代前端构建工具
- **axios**：HTTP 客户端

### AI
- **DeepSeek API**：情感分析和关键词提取

## 项目结构

```
sentiment-analysis/
├── backend/                    # 后端代码
│   ├── main.py                 # FastAPI 主文件
│   ├── models.py               # 数据模型
│   ├── database.py             # 数据库操作
│   ├── services/
│   │   └── analyzer.py         # 情感分析服务
│   └── requirements.txt        # Python 依赖
│
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── components/
│   │   │   ├── CommentInput.vue    # 评论输入组件
│   │   │   ├── ResultCard.vue      # 结果展示组件
│   │   │   └── StatsChart.vue      # 统计图表组件
│   │   ├── api/
│   │   │   └── client.js           # API 封装
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

## 快速开始

### 环境要求

- Python 3.8+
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

# 启动后端服务
python main.py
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

前端服务将在 `http://localhost:5173` 启动

### 访问应用

浏览器打开：`http://localhost:5173`

## API 接口

### 分析评论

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
  "results": [
    {
      "comment": "产品质量很好，物流很快！",
      "sentiment": "非常满意",
      "keywords": ["质量", "物流"]
    }
  ]
}
```

### 获取分析历史

**请求**
```http
GET /api/history?limit=10
```

**响应**
```json
{
  "results": [
    {
      "id": 1,
      "comment": "产品质量很好",
      "sentiment": "非常满意",
      "keywords": ["质量"],
      "created_at": "2025-01-15T10:30:00"
    }
  ]
}
```

更多接口请查看：`http://localhost:8000/docs`

## 使用说明

1. 在输入框中输入评论内容
2. 点击"分析"按钮
3. 查看分析结果（情感倾向 + 关键词）
4. 查看统计图表了解整体分布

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
- **数据验证**：Pydantic 自动验证请求参数
- **组件化设计**：Vue 组件可复用
- **错误处理**：完善的异常处理机制

## 开发计划

- [ ] 支持更多语言（英文、日文等）
- [ ] 添加用户认证
- [ ] 导出分析报告（PDF/Excel）
- [ ] 实时流式分析

## 常见问题

### Q: 后端启动失败？

A: 检查是否设置了 `DEEPSEEK_API_KEY` 环境变量

### Q: 前端无法连接后端？

A: 检查后端是否启动，以及 CORS 配置是否正确

### Q: 分析结果不准确？

A: 可以调整 `services/analyzer.py` 中的提示词模板

## 许可证

MIT License

## 联系方式

- GitHub: [@linzitong247-svg](https://github.com/linzitong247-svg)
- Email: linzitong247@gmail.com
