#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API测试用例Markdown转Excel转换器
将Markdown格式的API测试用例转换为Excel表格格式
"""

import re
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


class MarkdownToExcelConverter:
    def __init__(self, markdown_file, excel_file):
        self.markdown_file = markdown_file
        self.excel_file = excel_file
        self.workbook = Workbook()
        # 删除默认工作表
        self.workbook.remove(self.workbook.active)

    def parse_markdown_table(self, content):
        """解析Markdown表格"""
        lines = content.split('\n')
        tables = []
        current_table = []
        in_table = False

        for line in lines:
            line = line.strip()
            if line.startswith('|') and line.endswith('|'):
                if not in_table:
                    # 检查是否是表头分隔行
                    if '|' in line and not line.replace('|', '').replace('-', '').replace(' ', ''):
                        continue
                    in_table = True
                current_table.append(line)
            elif in_table and current_table:
                # 表格结束
                if current_table:
                    tables.append(current_table)
                current_table = []
                in_table = False

        # 处理最后一个表格
        if current_table:
            tables.append(current_table)

        return tables

    def parse_table_to_data(self, table_lines):
        """将表格行转换为数据"""
        if len(table_lines) < 2:
            return [], []

        # 解析表头
        header_line = table_lines[0]
        headers = [col.strip() for col in header_line.split('|')[1:-1]]

        # 解析数据行
        data = []
        for line in table_lines[1:]:
            if '|' in line:
                row_data = [col.strip() for col in line.split('|')[1:-1]]
                if len(row_data) == len(headers):
                    data.append(row_data)

        return headers, data

    def format_worksheet(self, worksheet, headers, data, title):
        """格式化工作表"""
        # 设置标题
        title_cell = worksheet.cell(row=1, column=1, value=title)
        title_cell.font = Font(size=14, bold=True)
        worksheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))

        # 设置表头
        header_row = 3
        for col, header in enumerate(headers, 1):
            cell = worksheet.cell(row=header_row, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")

        # 设置数据
        for row_idx, row_data in enumerate(data, header_row + 1):
            for col_idx, cell_value in enumerate(row_data, 1):
                cell = worksheet.cell(row=row_idx, column=col_idx, value=cell_value)
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

                # 为测试步骤列设置自动换行
                if "测试步骤" in headers[col_idx-1]:
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

        # 设置列宽
        for col in range(1, len(headers) + 1):
            column_letter = get_column_letter(col)
            if col == 1:  # 测试用例ID列
                worksheet.column_dimensions[column_letter].width = 15
            elif col == 2:  # 接口列
                worksheet.column_dimensions[column_letter].width = 25
            elif col == 3:  # 方法列
                worksheet.column_dimensions[column_letter].width = 8
            elif col == 4:  # 描述列
                worksheet.column_dimensions[column_letter].width = 30
            elif col == 5:  # 前置条件列
                worksheet.column_dimensions[column_letter].width = 20
            elif col == 6:  # 预期状态码列
                worksheet.column_dimensions[column_letter].width = 12
            elif col == 7:  # 测试步骤列
                worksheet.column_dimensions[column_letter].width = 50

        # 设置边框
        thin_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                           top=Side(style='thin'), bottom=Side(style='thin'))

        for row in range(1, len(data) + header_row + 1):
            for col in range(1, len(headers) + 1):
                cell = worksheet.cell(row=row, column=col)
                cell.border = thin_border

    def extract_section_tables(self, content):
        """提取各章节的表格"""
        sections = {}

        # 定义章节模式
        section_patterns = {
            '健康检查接口': r'## 健康检查接口\s*\n(.*?)(?=\n## |\n## 测试执行说明|\Z)',
            '认证接口': r'## 认证接口\s*\n(.*?)(?=\n## |\n## 测试执行说明|\Z)',
            '用户管理接口': r'## 用户管理接口\s*\n(.*?)(?=\n## |\n## 测试执行说明|\Z)',
            '文章管理接口': r'## 文章管理接口\s*\n(.*?)(?=\n## |\n## 测试执行说明|\Z)',
            '标签和搜索接口': r'## 标签和搜索接口\s*\n(.*?)(?=\n## |\n## 测试执行说明|\Z)',
            '管理员接口': r'## 管理员接口\s*\n(.*?)(?=\n## |\n## 测试执行说明|\Z)',
            '错误处理测试': r'## 错误处理测试\s*\n(.*?)(?=\n## |\n## 测试执行说明|\Z)'
        }

        for section_name, pattern in section_patterns.items():
            match = re.search(pattern, content, re.DOTALL)
            if match:
                section_content = match.group(1)
                tables = self.parse_markdown_table(section_content)
                if tables:
                    sections[section_name] = tables[0]  # 每个章节通常只有一个表格

        return sections

    def convert(self):
        """执行转换"""
        # 读取Markdown文件
        with open(self.markdown_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 提取各章节的表格
        sections = self.extract_section_tables(content)

        # 创建概览工作表
        overview_sheet = self.workbook.create_sheet("API概览")
        overview_data = [
            ["模块", "接口数量", "主要功能"],
            ["健康检查", "1", "系统状态检查"],
            ["认证接口", "4", "用户注册、登录、认证"],
            ["用户管理", "4", "用户信息、头像管理"],
            ["文章管理", "5", "文章CRUD操作"],
            ["标签和搜索", "3", "标签管理、文章搜索"],
            ["管理员接口", "2", "用户管理、权限控制"],
            ["总计", "19", "完整博客系统"]
        ]

        self.format_worksheet(overview_sheet, overview_data[0], overview_data[1:], "个人博客系统 API 接口概览")

        # 为每个章节创建工作表
        for section_name, table_lines in sections.items():
            headers, data = self.parse_table_to_data(table_lines)
            if headers and data:
                worksheet = self.workbook.create_sheet(section_name)
                self.format_worksheet(worksheet, headers, data, f"{section_name}测试用例")

        # 保存Excel文件
        self.workbook.save(self.excel_file)
        print(f"Excel文件已生成: {self.excel_file}")


def main():
    # 文件路径
    markdown_file = r"c:\Users\MACHENIKE\Desktop\个人博客系统\测试用例\接口测试用例\API测试用例.md"
    excel_file = r"c:\Users\MACHENIKE\Desktop\个人博客系统\测试用例\接口测试用例\API测试用例.xlsx"

    # 检查Markdown文件是否存在
    if not os.path.exists(markdown_file):
        print(f"错误: 找不到Markdown文件 {markdown_file}")
        return

    # 创建转换器并执行转换
    converter = MarkdownToExcelConverter(markdown_file, excel_file)
    converter.convert()

    print("转换完成！")
    print(f"Excel文件位置: {excel_file}")


if __name__ == "__main__":
    main()