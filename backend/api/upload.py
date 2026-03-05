"""
文件上传 API 路由
提供评论文件上传和解析的 RESTful 接口
"""

import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException, status

from config import MAX_FILE_SIZE, ALLOWED_EXTENSIONS
from services.file_parser import parse_file, FileParseError
from services.temp_storage import save_temp_file, TempStorageError


# 创建路由器
router = APIRouter(prefix="/api", tags=["上传"])


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    上传评论文件

    - 支持 .xlsx, .csv, .txt 格式
    - 文件大小限制: 10MB
    - 返回 file_id 用于后续分析

    Returns:
        {
            "file_id": "xxx",
            "filename": "original.xlsx",
            "comment_count": 100,
            "column_name": "评论",
            "preview": ["评论1", "评论2", ...]  # 前5条预览
        }
    """
    # 1. 验证文件扩展名
    if file.filename is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文件名不能为空"
        )

    # 获取文件扩展名（小写）
    _, ext = os.path.splitext(file.filename)
    ext = ext.lower()

    if ext not in ALLOWED_EXTENSIONS:
        allowed_ext_str = ", ".join(ALLOWED_EXTENSIONS)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件格式: {ext}。支持的格式: {allowed_ext_str}"
        )

    # 2. 读取文件内容并验证大小
    try:
        file_content = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"读取文件失败: {str(e)}"
        )

    file_size = len(file_content)
    if file_size > MAX_FILE_SIZE:
        max_size_mb = MAX_FILE_SIZE / (1024 * 1024)
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"文件大小超过限制。最大允许: {max_size_mb:.0f}MB"
        )

    if file_size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文件内容为空"
        )

    # 3. 生成唯一 file_id
    file_id = str(uuid.uuid4())

    # 4. 保存临时文件
    try:
        temp_file_path = save_temp_file(file_content, file_id, ext)
    except TempStorageError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

    # 5. 解析文件
    try:
        comments, column_name = parse_file(temp_file_path)
    except FileParseError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"解析文件失败: {str(e)}"
        )

    # 6. 构建响应
    preview_count = 5
    preview = comments[:preview_count]

    return {
        "file_id": file_id,
        "filename": file.filename,
        "comment_count": len(comments),
        "column_name": column_name,
        "preview": preview
    }
