"""
临时文件管理服务
负责管理上传文件和导出文件的临时存储与清理
"""

import time
from pathlib import Path
from typing import Optional

from config import TEMP_DIR, EXPORT_DIR, TEMP_FILE_RETENTION


class TempStorageError(Exception):
    """临时文件存储错误异常"""
    pass


def _ensure_dir(directory: Path) -> None:
    """
    确保目录存在，如果不存在则创建

    Args:
        directory: 目录路径
    """
    directory.mkdir(parents=True, exist_ok=True)


def get_temp_file_path(file_id: str, extension: str = "") -> Path:
    """
    获取临时文件的完整路径

    Args:
        file_id: 文件唯一标识符
        extension: 文件扩展名（包含点号，如 ".xlsx"），如果不传则自动查找

    Returns:
        临时文件的完整路径
    """
    # 确保扩展名以点号开头
    if extension and not extension.startswith('.'):
        extension = '.' + extension

    if extension:
        filename = f"{file_id}{extension}"
        return TEMP_DIR / filename

    # 如果没有传扩展名，自动查找匹配的文件
    if TEMP_DIR.exists():
        for file_path in TEMP_DIR.iterdir():
            if file_path.is_file() and file_path.stem == file_id:
                return file_path

    # 如果没找到，返回默认路径
    return TEMP_DIR / file_id


def save_temp_file(file_content: bytes, file_id: str, extension: str = "") -> str:
    """
    保存上传的文件到临时目录

    Args:
        file_content: 文件内容（字节）
        file_id: 文件唯一标识符
        extension: 文件扩展名（包含点号，如 ".xlsx"）

    Returns:
        保存的文件路径（字符串形式）

    Raises:
        TempStorageError: 保存文件失败
    """
    try:
        # 确保临时目录存在
        _ensure_dir(TEMP_DIR)

        # 获取文件路径
        file_path = get_temp_file_path(file_id, extension)

        # 写入文件
        file_path.write_bytes(file_content)

        return str(file_path)

    except Exception as e:
        raise TempStorageError(f"保存临时文件失败: {str(e)}")


def get_temp_file(file_id: str) -> Optional[bytes]:
    """
    根据 file_id 获取临时文件内容

    Args:
        file_id: 文件唯一标识符

    Returns:
        文件内容（字节），如果文件不存在则返回 None
    """
    # 查找以 file_id 开头的文件
    if not TEMP_DIR.exists():
        return None

    for file_path in TEMP_DIR.iterdir():
        if file_path.is_file() and file_path.stem == file_id:
            return file_path.read_bytes()

    return None


def delete_temp_file(file_id: str) -> bool:
    """
    删除指定的临时文件

    Args:
        file_id: 文件唯一标识符

    Returns:
        是否成功删除
    """
    if not TEMP_DIR.exists():
        return False

    for file_path in TEMP_DIR.iterdir():
        if file_path.is_file() and file_path.stem == file_id:
            try:
                file_path.unlink()
                return True
            except Exception:
                return False

    return False


def cleanup_temp_files() -> int:
    """
    清理超过保留时间的临时文件

    使用 config.TEMP_FILE_RETENTION（默认600秒）作为保留时间

    Returns:
        删除的文件数量
    """
    if not TEMP_DIR.exists():
        return 0

    deleted_count = 0
    current_time = time.time()
    retention_seconds = TEMP_FILE_RETENTION

    for file_path in TEMP_DIR.iterdir():
        if file_path.is_file():
            try:
                # 获取文件的修改时间
                file_mtime = file_path.stat().st_mtime

                # 检查是否超过保留时间
                if current_time - file_mtime > retention_seconds:
                    file_path.unlink()
                    deleted_count += 1

            except Exception:
                # 忽略删除失败的情况，继续处理其他文件
                continue

    return deleted_count


def get_export_file_path(filename: str) -> Path:
    """
    获取导出文件的完整路径

    Args:
        filename: 文件名

    Returns:
        导出文件的完整路径
    """
    return EXPORT_DIR / filename


def save_export_file(content: bytes, filename: str) -> str:
    """
    保存导出文件

    Args:
        content: 文件内容（字节）
        filename: 文件名

    Returns:
        文件路径（字符串形式）

    Raises:
        TempStorageError: 保存文件失败
    """
    try:
        # 确保导出目录存在
        _ensure_dir(EXPORT_DIR)

        # 获取文件路径
        file_path = get_export_file_path(filename)

        # 写入文件
        file_path.write_bytes(content)

        return str(file_path)

    except Exception as e:
        raise TempStorageError(f"保存导出文件失败: {str(e)}")


def get_export_file(filename: str) -> Optional[bytes]:
    """
    获取导出文件内容

    Args:
        filename: 文件名

    Returns:
        文件内容（字节），如果文件不存在则返回 None
    """
    file_path = get_export_file_path(filename)

    if not file_path.exists():
        return None

    try:
        return file_path.read_bytes()
    except Exception:
        return None


def delete_export_file(filename: str) -> bool:
    """
    删除指定的导出文件

    Args:
        filename: 文件名

    Returns:
        是否成功删除
    """
    file_path = get_export_file_path(filename)

    if not file_path.exists():
        return False

    try:
        file_path.unlink()
        return True
    except Exception:
        return False


def cleanup_export_files() -> int:
    """
    清理超过保留时间的导出文件

    使用 config.TEMP_FILE_RETENTION（默认600秒）作为保留时间

    Returns:
        删除的文件数量
    """
    if not EXPORT_DIR.exists():
        return 0

    deleted_count = 0
    current_time = time.time()
    retention_seconds = TEMP_FILE_RETENTION

    for file_path in EXPORT_DIR.iterdir():
        if file_path.is_file():
            try:
                # 获取文件的修改时间
                file_mtime = file_path.stat().st_mtime

                # 检查是否超过保留时间
                if current_time - file_mtime > retention_seconds:
                    file_path.unlink()
                    deleted_count += 1

            except Exception:
                # 忽略删除失败的情况，继续处理其他文件
                continue

    return deleted_count


# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    import uuid

    print("测试临时文件管理服务")
    print("=" * 50)

    # 测试保存临时文件
    test_id = str(uuid.uuid4())
    test_content = b"Hello, this is a test file content!"

    print(f"\n1. 测试保存临时文件")
    print(f"   文件ID: {test_id}")
    print(f"   内容: {test_content.decode()}")

    try:
        saved_path = save_temp_file(test_content, test_id, ".txt")
        print(f"   保存成功: {saved_path}")
    except TempStorageError as e:
        print(f"   保存失败: {e}")

    # 测试获取临时文件
    print(f"\n2. 测试获取临时文件")
    retrieved_content = get_temp_file(test_id)
    if retrieved_content:
        print(f"   获取成功: {retrieved_content.decode()}")
    else:
        print("   获取失败: 文件不存在")

    # 测试获取路径
    print(f"\n3. 测试获取文件路径")
    file_path = get_temp_file_path(test_id, ".txt")
    print(f"   文件路径: {file_path}")
    print(f"   文件存在: {file_path.exists()}")

    # 测试保存导出文件
    export_filename = f"export_{test_id}.txt"
    print(f"\n4. 测试保存导出文件")
    print(f"   文件名: {export_filename}")

    try:
        export_path = save_export_file(test_content, export_filename)
        print(f"   保存成功: {export_path}")
    except TempStorageError as e:
        print(f"   保存失败: {e}")

    # 测试获取导出文件
    print(f"\n5. 测试获取导出文件")
    export_content = get_export_file(export_filename)
    if export_content:
        print(f"   获取成功: {export_content.decode()}")
    else:
        print("   获取失败: 文件不存在")

    # 测试清理临时文件
    print(f"\n6. 测试清理临时文件")
    deleted = cleanup_temp_files()
    print(f"   删除了 {deleted} 个过期临时文件")

    # 测试删除临时文件
    print(f"\n7. 测试删除临时文件")
    if delete_temp_file(test_id):
        print("   删除成功")
    else:
        print("   删除失败")

    # 验证删除
    print(f"\n8. 验证文件已删除")
    retrieved_content = get_temp_file(test_id)
    if retrieved_content is None:
        print("   验证成功: 文件已不存在")
    else:
        print("   验证失败: 文件仍然存在")

    # 清理导出文件
    print(f"\n9. 清理测试导出文件")
    if delete_export_file(export_filename):
        print("   清理成功")
    else:
        print("   清理失败")

    print("\n" + "=" * 50)
    print("测试完成")
