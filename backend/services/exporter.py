"""
导出服务
支持将分析结果导出为 Excel、CSV、PDF 格式
"""

import pandas as pd
from io import BytesIO
from typing import List, Dict, Any
from datetime import datetime

# PDF 相关导入
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# 尝试注册中文字体
try:
    # Windows 系统字体路径
    pdfmetrics.registerFont(TTFont('SimSun', 'simsun.ttc'))
    CHINESE_FONT = 'SimSun'
except Exception:
    try:
        # 尝试其他常见中文字体
        pdfmetrics.registerFont(TTFont('SimHei', 'simhei.ttf'))
        CHINESE_FONT = 'SimHei'
    except Exception:
        # 如果找不到中文字体，使用默认字体
        CHINESE_FONT = 'Helvetica'


# =============================================================================
# Excel 导出
# =============================================================================

def export_to_excel(results: List[dict], stats: dict) -> bytes:
    """将分析结果导出为 Excel 文件

    Args:
        results: 分析结果列表，每项包含 comment, sentiment, keywords
        stats: 统计数据，包含 sentiment_stats 和 keyword_stats

    Returns:
        Excel 文件的字节数据
    """
    output = BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Sheet1: 详细结果
        _create_detail_sheet(writer, results)

        # Sheet2: 情感统计
        _create_sentiment_stats_sheet(writer, stats)

        # Sheet3: 关键词统计
        _create_keyword_stats_sheet(writer, stats)

    output.seek(0)
    return output.getvalue()


def _create_detail_sheet(writer: pd.ExcelWriter, results: List[dict]) -> None:
    """创建详细结果工作表"""
    # 准备数据
    data = []
    for i, result in enumerate(results, 1):
        keywords_str = ', '.join(result.get('keywords', []))
        data.append({
            '序号': i,
            '评论内容': result.get('comment', ''),
            '情感类别': result.get('sentiment', ''),
            '关键词': keywords_str
        })

    df = pd.DataFrame(data)

    # 写入工作表
    df.to_excel(writer, sheet_name='详细结果', index=False)

    # 调整列宽
    worksheet = writer.sheets['详细结果']
    worksheet.column_dimensions['A'].width = 8   # 序号
    worksheet.column_dimensions['B'].width = 50  # 评论内容
    worksheet.column_dimensions['C'].width = 12  # 情感类别
    worksheet.column_dimensions['D'].width = 30  # 关键词


def _create_sentiment_stats_sheet(writer: pd.ExcelWriter, stats: dict) -> None:
    """创建情感统计工作表"""
    sentiment_stats = stats.get('sentiment_stats', [])

    if sentiment_stats:
        df = pd.DataFrame(sentiment_stats)
        df.columns = ['情感类别', '数量', '占比(%)']
    else:
        df = pd.DataFrame({'情感类别': ['暂无数据'], '数量': [0], '占比(%)': [0]})

    df.to_excel(writer, sheet_name='情感统计', index=False)

    # 调整列宽
    worksheet = writer.sheets['情感统计']
    worksheet.column_dimensions['A'].width = 15
    worksheet.column_dimensions['B'].width = 10
    worksheet.column_dimensions['C'].width = 12


def _create_keyword_stats_sheet(writer: pd.ExcelWriter, stats: dict) -> None:
    """创建关键词统计工作表"""
    keyword_stats = stats.get('keyword_stats', [])

    if keyword_stats:
        df = pd.DataFrame(keyword_stats)
        df.columns = ['关键词', '出现次数', '占比(%)']
    else:
        df = pd.DataFrame({'关键词': ['暂无数据'], '出现次数': [0], '占比(%)': [0]})

    df.to_excel(writer, sheet_name='关键词统计', index=False)

    # 调整列宽
    worksheet = writer.sheets['关键词统计']
    worksheet.column_dimensions['A'].width = 20
    worksheet.column_dimensions['B'].width = 12
    worksheet.column_dimensions['C'].width = 12


# =============================================================================
# CSV 导出
# =============================================================================

def export_to_csv(results: List[dict]) -> bytes:
    """将分析结果导出为 CSV 文件

    Args:
        results: 分析结果列表，每项包含 comment, sentiment, keywords

    Returns:
        CSV 文件的字节数据
    """
    output = BytesIO()

    # 准备数据
    data = []
    for i, result in enumerate(results, 1):
        keywords_str = '; '.join(result.get('keywords', []))
        data.append({
            '序号': i,
            '评论': result.get('comment', ''),
            '情感': result.get('sentiment', ''),
            '关键词': keywords_str
        })

    df = pd.DataFrame(data)

    # 写入 CSV，使用 utf-8-sig 编码以支持中文
    df.to_csv(output, index=False, encoding='utf-8-sig')

    output.seek(0)
    return output.getvalue()


# =============================================================================
# PDF 导出
# =============================================================================

def export_to_pdf(results: List[dict], stats: dict) -> bytes:
    """将分析结果导出为 PDF 报告

    Args:
        results: 分析结果列表，每项包含 comment, sentiment, keywords
        stats: 统计数据，包含 sentiment_stats 和 keyword_stats

    Returns:
        PDF 文件的字节数据
    """
    output = BytesIO()

    # 创建 PDF 文档
    doc = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    # 获取样式
    styles = getSampleStyleSheet()

    # 创建自定义样式
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontName=CHINESE_FONT,
        fontSize=18,
        alignment=TA_CENTER,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontName=CHINESE_FONT,
        fontSize=14,
        spaceBefore=15,
        spaceAfter=10
    )

    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontName=CHINESE_FONT,
        fontSize=10,
        leading=14
    )

    # 构建文档内容
    story = []

    # 标题
    story.append(Paragraph('情感分析报告', title_style))
    story.append(Spacer(1, 0.5*cm))

    # 生成时间
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    story.append(Paragraph(f'生成时间: {current_time}', normal_style))
    story.append(Paragraph(f'总评论数: {len(results)}', normal_style))
    story.append(Spacer(1, 0.5*cm))

    # 情感分布
    story.append(Paragraph('一、情感分布统计', heading_style))
    sentiment_stats = stats.get('sentiment_stats', [])

    if sentiment_stats:
        sentiment_data = [['情感类别', '数量', '占比(%)']]
        for item in sentiment_stats:
            sentiment_data.append([
                str(item.get('sentiment', '')),
                str(item.get('count', 0)),
                f"{item.get('percentage', 0):.2f}%"
            ])

        sentiment_table = Table(sentiment_data, colWidths=[5*cm, 3*cm, 3*cm])
        sentiment_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), CHINESE_FONT),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(sentiment_table)
    else:
        story.append(Paragraph('暂无情感统计数据', normal_style))

    story.append(Spacer(1, 0.5*cm))

    # 关键词统计
    story.append(Paragraph('二、关键词统计', heading_style))
    keyword_stats = stats.get('keyword_stats', [])

    if keyword_stats:
        keyword_data = [['关键词', '出现次数', '占比(%)']]
        for item in keyword_stats:
            keyword_data.append([
                str(item.get('keyword', '')),
                str(item.get('count', 0)),
                f"{item.get('percentage', 0):.2f}%"
            ])

        keyword_table = Table(keyword_data, colWidths=[5*cm, 3*cm, 3*cm])
        keyword_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), CHINESE_FONT),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        story.append(keyword_table)
    else:
        story.append(Paragraph('暂无关键词统计数据', normal_style))

    story.append(Spacer(1, 0.5*cm))

    # 详细结果
    story.append(Paragraph('三、详细分析结果', heading_style))

    # 限制显示的结果数量，避免 PDF 过大
    max_results = min(len(results), 50)
    if len(results) > max_results:
        story.append(Paragraph(f'(显示前 {max_results} 条，共 {len(results)} 条)', normal_style))
        story.append(Spacer(1, 0.3*cm))

    for i, result in enumerate(results[:max_results], 1):
        comment = result.get('comment', '')
        sentiment = result.get('sentiment', '')
        keywords = ', '.join(result.get('keywords', []))

        # 每条评论的详情
        detail_text = f'{i}. 评论: {comment}'
        story.append(Paragraph(detail_text, normal_style))

        sentiment_text = f'   情感: {sentiment}'
        story.append(Paragraph(sentiment_text, normal_style))

        if keywords:
            keywords_text = f'   关键词: {keywords}'
            story.append(Paragraph(keywords_text, normal_style))

        story.append(Spacer(1, 0.2*cm))

    # 生成 PDF
    doc.build(story)

    output.seek(0)
    return output.getvalue()


# =============================================================================
# 辅助函数
# =============================================================================

def get_export_filename(analysis_id: str, format: str) -> str:
    """生成导出文件名

    Args:
        analysis_id: 分析任务ID
        format: 导出格式 (excel, csv, pdf)

    Returns:
        文件名字符串
    """
    # 格式映射到扩展名
    format_ext_map = {
        'excel': 'xlsx',
        'csv': 'csv',
        'pdf': 'pdf',
        'xlsx': 'xlsx'
    }

    ext = format_ext_map.get(format.lower(), format.lower())
    return f"analysis_{analysis_id}.{ext}"


def get_content_type(format: str) -> str:
    """获取导出格式的 MIME 类型

    Args:
        format: 导出格式

    Returns:
        MIME 类型字符串
    """
    content_types = {
        'excel': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'csv': 'text/csv',
        'pdf': 'application/pdf'
    }
    return content_types.get(format.lower(), 'application/octet-stream')
