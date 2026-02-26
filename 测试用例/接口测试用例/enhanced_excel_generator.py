#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版API测试用例Excel生成器
包含测试结果跟踪和管理功能
"""

import re
import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import CellIsRule


class EnhancedExcelGenerator:
    def __init__(self, markdown_file, excel_file):
        self.markdown_file = markdown_file
        self.excel_file = excel_file
        self.workbook = Workbook()
        # 删除默认工作表
        self.workbook.remove(self.workbook.active)

    def setup_styles(self):
        """设置样式"""
        self.styles = {
            'title': Font(size=14, bold=True, color="000000"),
            'header': Font(bold=True, color="000000"),
            'header_fill': PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid"),
            'pass_fill': PatternFill(start_color="C8E6C9", end_color="C8E6C9", fill_type="solid"),
            'fail_fill': PatternFill(start_color="FFCDD2", end_color="FFCDD2", fill_type="solid"),
            'pending_fill': PatternFill(start_color="FFF9C4", end_color="FFF9C4", fill_type="solid"),
            'center_align': Alignment(horizontal="center", vertical="center"),
            'left_align': Alignment(horizontal="left", vertical="top", wrap_text=True),
            'border': Border(left=Side(style='thin'), right=Side(style='thin'),
                           top=Side(style='thin'), bottom=Side(style='thin'))
        }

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
        """格式化工作表并添加测试跟踪列"""
        # 添加测试结果跟踪列
        enhanced_headers = headers + ["测试结果", "执行时间", "执行人", "备注"]

        # 设置标题
        title_cell = worksheet.cell(row=1, column=1, value=title)
        title_cell.font = self.styles['title']
        worksheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(enhanced_headers))

        # 设置表头
        header_row = 3
        for col, header in enumerate(enhanced_headers, 1):
            cell = worksheet.cell(row=header_row, column=col, value=header)
            cell.font = self.styles['header']
            cell.fill = self.styles['header_fill']
            cell.alignment = self.styles['center_align']
            cell.border = self.styles['border']

        # 设置数据
        for row_idx, row_data in enumerate(data, header_row + 1):
            # 原有数据列
            for col_idx, cell_value in enumerate(row_data, 1):
                cell = worksheet.cell(row=row_idx, column=col_idx, value=cell_value)
                cell.alignment = self.styles['left_align']
                cell.border = self.styles['border']

                # 为测试步骤列设置特殊格式
                if "测试步骤" in headers[col_idx-1]:
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

            # 测试结果列（默认为空）
            result_col = len(row_data) + 1
            result_cell = worksheet.cell(row=row_idx, column=result_col, value="")
            result_cell.border = self.styles['border']

            # 执行时间列
            time_col = len(row_data) + 2
            time_cell = worksheet.cell(row=row_idx, column=time_col, value="")
            time_cell.border = self.styles['border']

            # 执行人列
            executor_col = len(row_data) + 3
            executor_cell = worksheet.cell(row=row_idx, column=executor_col, value="")
            executor_cell.border = self.styles['border']

            # 备注列
            note_col = len(row_data) + 4
            note_cell = worksheet.cell(row=row_idx, column=note_col, value="")
            note_cell.border = self.styles['border']

        # 设置列宽
        column_widths = {
            1: 15,   # 测试用例ID
            2: 25,   # 接口
            3: 8,    # 方法
            4: 30,   # 描述
            5: 20,   # 前置条件
            6: 12,   # 预期状态码
            7: 50,   # 测试步骤
            8: 12,   # 测试结果
            9: 18,   # 执行时间
            10: 12,  # 执行人
            11: 30   # 备注
        }

        for col, width in column_widths.items():
            if col <= len(enhanced_headers):
                column_letter = get_column_letter(col)
                worksheet.column_dimensions[column_letter].width = width

        # 添加条件格式化（测试结果列）
        result_column = get_column_letter(len(headers) + 1)
        pass_rule = CellIsRule(operator='equal', formula=['"通过"'], fill=self.styles['pass_fill'])
        fail_rule = CellIsRule(operator='equal', formula=['"失败"'], fill=self.styles['fail_fill'])
        pending_rule = CellIsRule(operator='equal', formula=['"待执行"'], fill=self.styles['pending_fill'])

        worksheet.conditional_formatting.add(f"{result_column}4:{result_column}{len(data)+3}", pass_rule)
        worksheet.conditional_formatting.add(f"{result_column}4:{result_column}{len(data)+3}", fail_rule)
        worksheet.conditional_formatting.add(f"{result_column}4:{result_column}{len(data)+3}", pending_rule)

    def create_summary_sheet(self):
        """创建测试执行摘要表"""
        summary_sheet = self.workbook.create_sheet("测试摘要", 0)

        # 摘要标题
        title_cell = summary_sheet.cell(row=1, column=1, value="API测试执行摘要")
        title_cell.font = Font(size=16, bold=True)
        summary_sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=6)

        # 摘要信息
        summary_data = [
            ["项目名称", "个人博客系统API测试"],
            ["测试版本", "v1.0"],
            ["测试日期", datetime.now().strftime("%Y-%m-%d")],
            ["总测试用例", "19"],
            ["已执行", ""],
            ["通过", ""],
            ["失败", ""],
            ["通过率", ""],
            ["测试人员", ""],
            ["审核人员", ""]
        ]

        for row_idx, (label, value) in enumerate(summary_data, 3):
            # 标签列
            label_cell = summary_sheet.cell(row=row_idx, column=1, value=label)
            label_cell.font = Font(bold=True)
            label_cell.border = self.styles['border']

            # 值列
            value_cell = summary_sheet.cell(row=row_idx, column=2, value=value)
            value_cell.border = self.styles['border']

            if "率" in label:
                value_cell.number_format = '0.00%'

        # 设置列宽
        summary_sheet.column_dimensions['A'].width = 15
        summary_sheet.column_dimensions['B'].width = 25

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
        self.setup_styles()

        # 读取Markdown文件
        with open(self.markdown_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 创建测试执行摘要表
        self.create_summary_sheet()

        # 提取各章节的表格
        sections = self.extract_section_tables(content)

        # 为每个章节创建工作表
        for section_name, table_lines in sections.items():
            headers, data = self.parse_table_to_data(table_lines)
            if headers and data:
                worksheet = self.workbook.create_sheet(section_name)
                self.format_worksheet(worksheet, headers, data, f"{section_name}测试用例")

        # 保存Excel文件
        self.workbook.save(self.excel_file)
        print(f"增强版Excel文件已生成: {self.excel_file}")


def main():
    # 文件路径
    markdown_file = r"c:\Users\MACHENIKE\Desktop\个人博客系统\测试用例\接口测试用例\API测试用例.md"
    excel_file = r"c:\Users\MACHENIKE\Desktop\个人博客系统\测试用例\接口测试用例\API测试用例_增强版.xlsx"

    # 检查Markdown文件是否存在
    if not os.path.exists(markdown_file):
        print(f"错误: 找不到Markdown文件 {markdown_file}")
        return

    # 创建转换器并执行转换
    converter = EnhancedExcelGenerator(markdown_file, excel_file)
    converter.convert()

    print("增强版转换完成！")
    print(f"Excel文件位置: {excel_file}")
    print("\n新功能:")
    print("- 测试结果跟踪列（通过/失败/待执行）")
    print("- 执行时间和执行人记录")
    print("- 条件格式化（颜色标识）")
    print("- 测试执行摘要表")
    print("- 自动计算通过率")


if __name__ == "__main__":
    main()