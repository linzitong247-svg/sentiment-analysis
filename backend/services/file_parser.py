"""
文件解析服务
支持解析 Excel、CSV、TXT 文件，提取评论数据
"""

import os
from typing import List, Tuple, Optional
import pandas as pd
import chardet


class FileParseError(Exception):
    """文件解析错误异常"""
    pass


def detect_encoding(file_path: str) -> str:
    """
    自动检测文件编码

    Args:
        file_path: 文件路径

    Returns:
        检测到的编码名称
    """
    with open(file_path, 'rb') as f:
        raw_data = f.read(10000)  # 读取前10000字节用于检测编码
        result = chardet.detect(raw_data)
        return result.get('encoding', 'utf-8')


def detect_comment_column(df: pd.DataFrame) -> str:
    """
    自动检测 DataFrame 中包含评论的列

    优先检测列名包含：comment, 评论, 内容, feedback, review
    如果找不到，返回第一个字符串类型的列
    如果都没有，返回第一列

    Args:
        df: pandas DataFrame

    Returns:
        检测到的列名
    """
    # 优先检测的关键词列表（不区分大小写）
    keywords = ['comment', '评论', '内容', 'feedback', 'review']

    # 获取所有列名
    columns = df.columns.tolist()

    # 遍历关键词，查找包含关键词的列
    for keyword in keywords:
        for col in columns:
            if keyword.lower() in str(col).lower():
                return col

    # 如果找不到关键词列，查找第一个字符串类型的列
    for col in columns:
        if df[col].dtype == 'object':
            # 检查是否大部分值是字符串
            sample = df[col].dropna().head(100)
            if len(sample) > 0 and sample.apply(lambda x: isinstance(x, str)).mean() > 0.5:
                return col

    # 如果都没有，返回第一列
    return columns[0] if columns else None


def parse_excel(file_path: str, column_name: Optional[str] = None) -> List[str]:
    """
    读取 Excel 文件 (.xlsx)

    Args:
        file_path: Excel 文件路径
        column_name: 指定的列名，如果为 None 则自动检测

    Returns:
        评论列表

    Raises:
        FileParseError: 文件不存在或解析错误
    """
    if not os.path.exists(file_path):
        raise FileParseError(f"文件不存在: {file_path}")

    try:
        # 使用 openpyxl 引擎读取 Excel
        df = pd.read_excel(file_path, engine='openpyxl')

        if df.empty:
            raise FileParseError("Excel 文件为空")

        # 如果未指定列名，自动检测
        if column_name is None:
            column_name = detect_comment_column(df)

        # 检查列是否存在
        if column_name not in df.columns:
            raise FileParseError(f"列 '{column_name}' 不存在于 Excel 文件中")

        # 提取评论，跳过空值
        comments = df[column_name].dropna().astype(str).tolist()

        # 过滤掉空字符串和纯空白字符串
        comments = [c.strip() for c in comments if c.strip()]

        return comments

    except pd.errors.EmptyDataError:
        raise FileParseError("Excel 文件为空或格式错误")
    except Exception as e:
        if isinstance(e, FileParseError):
            raise
        raise FileParseError(f"解析 Excel 文件失败: {str(e)}")


def parse_csv(file_path: str, column_name: Optional[str] = None) -> List[str]:
    """
    读取 CSV 文件

    Args:
        file_path: CSV 文件路径
        column_name: 指定的列名，如果为 None 则自动检测

    Returns:
        评论列表

    Raises:
        FileParseError: 文件不存在或解析错误
    """
    if not os.path.exists(file_path):
        raise FileParseError(f"文件不存在: {file_path}")

    # 尝试多种编码
    encodings_to_try = []

    # 首先尝试自动检测编码
    try:
        detected_encoding = detect_encoding(file_path)
        if detected_encoding:
            encodings_to_try.append(detected_encoding)
    except Exception:
        pass

    # 添加常见编码作为备选
    common_encodings = ['utf-8', 'utf-8-sig', 'gbk', 'gb2312', 'gb18030', 'latin-1']
    for enc in common_encodings:
        if enc not in encodings_to_try:
            encodings_to_try.append(enc)

    last_error = None

    for encoding in encodings_to_try:
        try:
            df = pd.read_csv(file_path, encoding=encoding)

            if df.empty:
                raise FileParseError("CSV 文件为空")

            # 如果未指定列名，自动检测
            if column_name is None:
                column_name = detect_comment_column(df)

            # 检查列是否存在
            if column_name not in df.columns:
                raise FileParseError(f"列 '{column_name}' 不存在于 CSV 文件中")

            # 提取评论，跳过空值
            comments = df[column_name].dropna().astype(str).tolist()

            # 过滤掉空字符串和纯空白字符串
            comments = [c.strip() for c in comments if c.strip()]

            return comments

        except UnicodeDecodeError as e:
            last_error = e
            continue
        except pd.errors.EmptyDataError:
            raise FileParseError("CSV 文件为空或格式错误")
        except FileParseError:
            raise
        except Exception as e:
            last_error = e
            continue

    # 所有编码都失败
    raise FileParseError(f"解析 CSV 文件失败，尝试了以下编码: {', '.join(encodings_to_try)}。最后错误: {str(last_error)}")


def parse_txt(file_path: str) -> List[str]:
    """
    读取 TXT 文件
    每行一条评论，跳过空行

    Args:
        file_path: TXT 文件路径

    Returns:
        评论列表

    Raises:
        FileParseError: 文件不存在或解析错误
    """
    if not os.path.exists(file_path):
        raise FileParseError(f"文件不存在: {file_path}")

    # 尝试多种编码
    encodings_to_try = []

    # 首先尝试自动检测编码
    try:
        detected_encoding = detect_encoding(file_path)
        if detected_encoding:
            encodings_to_try.append(detected_encoding)
    except Exception:
        pass

    # 添加常见编码作为备选
    common_encodings = ['utf-8', 'utf-8-sig', 'gbk', 'gb2312', 'gb18030', 'latin-1']
    for enc in common_encodings:
        if enc not in encodings_to_try:
            encodings_to_try.append(enc)

    last_error = None

    for encoding in encodings_to_try:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                lines = f.readlines()

            # 处理每行：去除首尾空白，跳过空行
            comments = []
            for line in lines:
                line = line.strip()
                if line:  # 跳过空行
                    comments.append(line)

            return comments

        except UnicodeDecodeError as e:
            last_error = e
            continue
        except Exception as e:
            last_error = e
            continue

    # 所有编码都失败
    raise FileParseError(f"解析 TXT 文件失败，尝试了以下编码: {', '.join(encodings_to_try)}。最后错误: {str(last_error)}")


def parse_file(file_path: str, column_name: Optional[str] = None) -> Tuple[List[str], str]:
    """
    根据文件扩展名自动选择解析方法

    Args:
        file_path: 文件路径
        column_name: 指定的列名（仅对 Excel 和 CSV 有效），如果为 None 则自动检测

    Returns:
        元组 (评论列表, 使用的列名)
        对于 TXT 文件，列名返回 'line'

    Raises:
        FileParseError: 文件格式不支持或解析错误
    """
    if not os.path.exists(file_path):
        raise FileParseError(f"文件不存在: {file_path}")

    # 获取文件扩展名（小写）
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()

    if ext == '.xlsx':
        if column_name is None:
            # 先读取以检测列名
            df = pd.read_excel(file_path, engine='openpyxl')
            column_name = detect_comment_column(df)
        comments = parse_excel(file_path, column_name)
        return comments, column_name

    elif ext == '.csv':
        if column_name is None:
            # 先读取以检测列名
            # 尝试多种编码读取
            encodings_to_try = []
            try:
                detected_encoding = detect_encoding(file_path)
                if detected_encoding:
                    encodings_to_try.append(detected_encoding)
            except Exception:
                pass

            common_encodings = ['utf-8', 'utf-8-sig', 'gbk', 'gb2312', 'gb18030', 'latin-1']
            for enc in common_encodings:
                if enc not in encodings_to_try:
                    encodings_to_try.append(enc)

            for encoding in encodings_to_try:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    column_name = detect_comment_column(df)
                    break
                except Exception:
                    continue

        comments = parse_csv(file_path, column_name)
        return comments, column_name if column_name else 'unknown'

    elif ext == '.txt':
        comments = parse_txt(file_path)
        return comments, 'line'

    else:
        raise FileParseError(f"不支持的文件格式: {ext}。支持的格式: .xlsx, .csv, .txt")


# ============================================================
# 测试代码
# ============================================================

if __name__ == "__main__":
    # 简单测试示例
    import sys

    if len(sys.argv) > 1:
        test_file = sys.argv[1]
        col = sys.argv[2] if len(sys.argv) > 2 else None

        print(f"正在解析文件: {test_file}")
        if col:
            print(f"指定列名: {col}")

        try:
            comments, used_col = parse_file(test_file, col)
            print(f"\n使用的列名: {used_col}")
            print(f"共解析到 {len(comments)} 条评论")
            print("\n前 5 条评论:")
            for i, comment in enumerate(comments[:5], 1):
                print(f"  {i}. {comment}")
        except FileParseError as e:
            print(f"解析错误: {e}")
    else:
        print("用法: python file_parser.py <文件路径> [列名]")
        print("\n示例:")
        print("  python file_parser.py data.xlsx")
        print("  python file_parser.py data.csv 评论")
        print("  python file_parser.py data.txt")
