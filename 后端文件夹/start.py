#!/usr/bin/env python3
"""
个人博客系统启动脚本
"""

import os
import sys
import subprocess

# 导入配置
from config import DATABASE_PATH, HOST, PORT, DEBUG

def check_requirements():
    """检查依赖是否已安装"""
    try:
        import fastapi
        import uvicorn
        import pydantic
        import bcrypt
        import jwt
        print("✅ 依赖检查通过")
        return True
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def check_database():
    """检查数据库文件是否存在"""
    if DATABASE_PATH.exists():
        print(f"✅ 数据库文件存在: {DATABASE_PATH}")
        return True
    else:
        print(f"❌ 数据库文件不存在: {DATABASE_PATH}")
        print("请先运行数据库初始化:")
        print("cd ../数据库初始化")
        print("python init_database_sqlite.py")
        return False

def start_server():
    """启动服务器"""
    print("🚀 启动个人博客系统 API 服务器...")
    print("=" * 50)

    # 检查依赖
    if not check_requirements():
        return False

    # 检查数据库
    if not check_database():
        return False

    print("🌐 服务器信息:")
    print(f"   地址: http://{HOST}:{PORT}")
    print(f"   API 文档: http://{HOST}:{PORT}/docs")
    print(f"   API 可视化: http://{HOST}:{PORT}/redoc")
    print()

    try:
        # 启动 uvicorn 服务器
        cmd = [sys.executable, "-m", "uvicorn", "main:app", "--host", HOST, "--port", str(PORT), "--reload" if DEBUG else ""]
        subprocess.run(cmd, cwd=os.getcwd())
        return True
    except KeyboardInterrupt:
        print("\n🛑 服务器已停止")
        return True
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        return False

if __name__ == "__main__":
    success = start_server()
    if not success:
        sys.exit(1)