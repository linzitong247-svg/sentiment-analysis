# 评论情感分析 API 后端

基于 FastAPI 构建的评论情感分析和关键词提取系统后端。

---

## 功能特性

- ✅ 批量分析评论情感（非常满意/一般/不满意）
- ✅ 自动提取评论关键词
- ✅ 生成统计分析报告
- ✅ 分析历史记录查询
- ✅ 自动生成的 API 文档
- ✅ CORS 支持，方便前端调用

---

## 技术栈

- **FastAPI** - 现代化的 Python Web 框架
- **Pydantic** - 数据验证
- **DeepSeek API** - LLM 分析
- **Pandas** - 数据统计
- **Tenacity** - 重试机制

---

## 快速开始

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 DeepSeek API Key：

```bash
DEEPSEEK_API_KEY=sk-your-api-key-here
```

### 3. 启动服务

```bash
python main.py
```

或使用 uvicorn：

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问 API 文档

打开浏览器访问：`http://localhost:8000/docs`

---

## API 接口

### 1. 批量分析评论

**POST** `/api/analyze`

**请求体**：
```json
{
  "comments": [
    "包装精美，超出预期！",
    "质量太差了，不满意",
    "一般般，没什么特别的"
  ]
}
```

**响应**：
```json
{
  "analysis_id": "analysis_20250202_123456_abc123",
  "total_count": 3,
  "results": [
    {
      "comment": "包装精美，超出预期！",
      "sentiment": "非常满意",
      "keywords": ["包装", "精美", "超出预期"]
    }
  ],
  "status": "completed"
}
```

---

### 2. 获取统计报告

**GET** `/api/stats/{analysis_id}`

**响应**：
```json
{
  "analysis_id": "analysis_20250202_123456_abc123",
  "total_count": 30,
  "sentiment_stats": [
    {"sentiment": "非常满意", "count": 12, "percentage": 40.0},
    {"sentiment": "一般", "count": 9, "percentage": 30.0},
    {"sentiment": "不满意", "count": 9, "percentage": 30.0}
  ],
  "keyword_stats": [
    {"keyword": "包装精美", "count": 15, "percentage": 50.0},
    {"keyword": "做工好", "count": 9, "percentage": 30.0}
  ],
  "created_at": "2025-02-02T12:34:56"
}
```

---

### 3. 获取历史记录

**GET** `/api/history?limit=20&skip=0`

**响应**：
```json
{
  "analyses": [
    {
      "analysis_id": "analysis_20250202_123456_abc123",
      "total_count": 30,
      "created_at": "2025-02-02T12:34:56",
      "status": "completed"
    }
  ],
  "total_count": 1
}
```

---

### 4. 健康检查

**GET** `/api/health`

**响应**：
```json
{
  "status": "healthy",
  "service": "评论情感分析 API",
  "version": "1.0.0"
}
```

---

## 项目结构

```
backend/
├── main.py              # FastAPI 主入口
├── api/
│   ├── __init__.py
│   └── analyze.py       # 分析相关路由
├── services/
│   └── analyzer.py      # 核心分析逻辑
├── models/
│   └── schemas.py       # Pydantic 数据模型
├── requirements.txt     # Python 依赖
├── .env.example         # 环境变量示例
└── README.md            # 本文件
```

---

## 开发说明

### 添加新接口

1. 在 `api/` 目录下创建新的路由文件
2. 在 `main.py` 中注册路由

### 修改分析逻辑

核心分析逻辑在 `services/analyzer.py` 中，包含：
- `DeepSeekClient` - API 客户端
- `CommentAnalyzer` - 批量分析器
- `StatisticsReporter` - 统计报告生成器

---

## 生产部署

### 使用 Docker

```bash
docker build -t sentiment-api .
docker run -p 8000:8000 --env-file .env sentiment-api
```

### 使用 systemd

创建 `/etc/systemd/system/sentiment-api.service`：

```ini
[Unit]
Description=Sentiment Analysis API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/backend
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000

[Install]
WantedBy=multi-user.target
```

---

## License

MIT
