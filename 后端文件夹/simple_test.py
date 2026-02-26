#!/usr/bin/env python3
"""
简单测试脚本
"""

print("开始测试...")

try:
    print("1. 测试基本导入...")
    import sys
    print(f"Python版本: {sys.version}")

    print("2. 测试路径...")
    from pathlib import Path
    current_dir = Path(__file__).parent
    print(f"当前目录: {current_dir}")

    print("3. 测试config导入...")
    from config import DATABASE_PATH, HOST, PORT
    print(f"数据库路径: {DATABASE_PATH}")
    print(f"数据库存在: {DATABASE_PATH.exists()}")
    print(f"主机: {HOST}, 端口: {PORT}")

    print("4. 测试main导入...")
    from main import app
    print(f"应用标题: {app.title}")
    print(f"应用版本: {app.version}")

    print("✅ 所有测试通过！")

except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()