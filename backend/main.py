"""
FastAPI 主入口
评论情感分析系统后端
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.analyze import router as analyze_router
from api.upload import router as upload_router
from api.export import router as export_router
from api.websocket import router as websocket_router

# 创建 FastAPI 应用
app = FastAPI(
    title="评论情感分析 API",
    description="基于 DeepSeek API 的客户评论情感分析和关键词提取系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS 中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vue 开发服务器
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(analyze_router)
app.include_router(upload_router)
app.include_router(export_router)
app.include_router(websocket_router)


# =============================================================================
# 根路径
# =============================================================================

@app.get("/")
async def root():
    """根路径欢迎信息"""
    return {
        "message": "评论情感分析 API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


# =============================================================================
# 启动说明
# =============================================================================

if __name__ == "__main__":
    import uvicorn

    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║                                                            ║
    ║        评论情感分析系统 - FastAPI 后端                      ║
    ║                                                            ║
    ║        API 文档: http://localhost:8000/docs                ║
    ║        健康检查: http://localhost:8000/api/health          ║
    ║                                                            ║
    ╚════════════════════════════════════════════════════════════╝
    """)

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
