"""
导出 API 路由
提供分析结果导出为 Excel、CSV、PDF 格式的接口
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from io import BytesIO

from services.exporter import (
    export_to_excel,
    export_to_csv,
    export_to_pdf,
    get_export_filename,
    get_content_type
)
from api.analyze import analysis_storage


# 创建路由器
router = APIRouter(prefix="/api", tags=["导出"])


@router.get("/export/{analysis_id}")
async def export_analysis(analysis_id: str, format: str = "xlsx"):
    """
    导出分析结果

    - **analysis_id**: 分析任务ID
    - **format**: 导出格式 (xlsx, csv, pdf)

    Returns:
        文件下载
    """
    # 检查分析任务是否存在
    if analysis_id not in analysis_storage:
        raise HTTPException(status_code=404, detail="分析任务不存在")

    analysis = analysis_storage[analysis_id]
    results = analysis["results"]
    stats = analysis["stats"]

    # 根据格式导出
    format_lower = format.lower()

    if format_lower == "xlsx":
        content = export_to_excel(results, stats)
    elif format_lower == "csv":
        content = export_to_csv(results)
    elif format_lower == "pdf":
        content = export_to_pdf(results, stats)
    else:
        raise HTTPException(status_code=400, detail=f"不支持的导出格式: {format}")

    # 生成文件名
    filename = get_export_filename(analysis_id, format_lower)
    content_type = get_content_type(format_lower)

    # 返回文件流
    return StreamingResponse(
        BytesIO(content),
        media_type=content_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )
