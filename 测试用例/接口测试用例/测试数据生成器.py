#!/usr/bin/env python3
"""
个人博客系统测试数据生成脚本
用于准备测试环境和演示数据
"""

import sqlite3
import os
import sys
from pathlib import Path

# 添加项目路径
sys.path.append(str(Path(__file__).parent.parent.parent / "后端文件夹"))

try:
    from config import DATABASE_PATH
except ImportError:
    # 如果config不存在，使用默认路径
    DATABASE_PATH = Path(__file__).parent.parent.parent / "数据库初始化" / "blog_database.db"

def create_test_database():
    """创建测试数据库"""
    print("🗄️ 创建测试数据库...")

    if DATABASE_PATH.exists():
        print(f"❌ 数据库已存在: {DATABASE_PATH}")
        choice = input("是否要重新创建？(y/N): ").lower().strip()
        if choice != 'y':
            return False
        DATABASE_PATH.unlink()

    # 复制原始数据库
    original_db = Path(__file__).parent.parent.parent / "数据库初始化" / "blog_database.db"
    if original_db.exists():
        import shutil
        shutil.copy2(original_db, DATABASE_PATH)
        print(f"✅ 已复制数据库到: {DATABASE_PATH}")
        return True
    else:
        print(f"❌ 原始数据库不存在: {original_db}")
        return False

def add_test_users():
    """添加测试用户"""
    print("👥 添加测试用户...")

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    test_users = [
        ("testuser1", "test1@example.com", "password123", "reader"),
        ("testuser2", "test2@example.com", "password123", "reader"),
        ("testblogger", "blogger@example.com", "password123", "blogger"),
        ("testadmin", "testadmin@example.com", "password123", "admin"),
    ]

    try:
        for username, email, password, role in test_users:
            # 检查用户是否已存在
            cursor.execute("SELECT user_id FROM users WHERE userName = ? OR email = ?",
                          (username, email))
            if cursor.fetchone():
                print(f"⚠️ 用户已存在: {username}")
                continue

            # 插入用户
            cursor.execute("""
                INSERT INTO users (userName, email, password, role, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'active', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """, (username, email, password, role))

            user_id = cursor.lastrowid
            print(f"✅ 添加用户: {username} (ID: {user_id}, 角色: {role})")

        conn.commit()

    except Exception as e:
        print(f"❌ 添加用户失败: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

    return True

def add_test_articles():
    """添加测试文章"""
    print("📝 添加测试文章...")

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    test_articles = [
        (2, "Python基础教程", "Python是一门简单易学的编程语言...", "Python", "published"),
        (2, "Web开发入门", "学习HTML、CSS和JavaScript的基础知识...", "Web开发", "published"),
        (2, "数据库设计原则", "良好的数据库设计是系统成功的关键...", "数据库", "published"),
        (3, "机器学习简介", "机器学习是人工智能的重要分支...", "AI", "draft"),
        (3, "数据结构与算法", "掌握数据结构和算法是程序员的基本功...", "算法", "published"),
        (2, "系统架构设计", "大型系统架构设计的最佳实践...", "架构", "draft"),
    ]

    try:
        for user_id, title, content, tag, status in test_articles:
            # 插入文章
            cursor.execute("""
                INSERT INTO articles (user_id, articleName, content, tag, status,
                                   view_count, created_at, updated_at, published_at)
                VALUES (?, ?, ?, ?, ?, 0, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP,
                       CASE WHEN ? = 'published' THEN CURRENT_TIMESTAMP ELSE NULL END)
            """, (user_id, title, content, tag, status, status))

            article_id = cursor.lastrowid
            print(f"✅ 添加文章: {title} (ID: {article_id}, 状态: {status})")

        conn.commit()

    except Exception as e:
        print(f"❌ 添加文章失败: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

    return True

def add_test_tags():
    """添加测试标签"""
    print("🏷️ 添加测试标签...")

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    test_tags = [
        ("前端开发", "前端技术相关文章"),
        ("后端开发", "后端技术相关文章"),
        ("DevOps", "运维和部署相关"),
        ("测试", "软件测试相关"),
        ("设计模式", "编程设计模式"),
    ]

    try:
        for tag_name, description in test_tags:
            # 检查标签是否已存在
            cursor.execute("SELECT tag_id FROM tags WHERE tag_name = ?", (tag_name,))
            if cursor.fetchone():
                print(f"⚠️ 标签已存在: {tag_name}")
                continue

            # 插入标签
            cursor.execute("""
                INSERT INTO tags (tag_name, description, created_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
            """, (tag_name, description))

            tag_id = cursor.lastrowid
            print(f"✅ 添加标签: {tag_name} (ID: {tag_id})")

        conn.commit()

    except Exception as e:
        print(f"❌ 添加标签失败: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

    return True

def update_article_tags():
    """更新文章标签关联"""
    print("🔗 更新文章标签关联...")

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    try:
        # 获取所有文章和标签
        cursor.execute("SELECT article_id, tag FROM articles WHERE tag IS NOT NULL")
        articles = cursor.fetchall()

        cursor.execute("SELECT tag_id, tag_name FROM tags")
        tags = {tag_name: tag_id for tag_id, tag_name in cursor.fetchall()}

        for article_id, tag_name in articles:
            if tag_name in tags:
                tag_id = tags[tag_name]
                # 检查关联是否已存在
                cursor.execute("""
                    SELECT 1 FROM article_tags
                    WHERE article_id = ? AND tag_id = ?
                """, (article_id, tag_id))

                if not cursor.fetchone():
                    cursor.execute("""
                        INSERT INTO article_tags (article_id, tag_id, created_at)
                        VALUES (?, ?, CURRENT_TIMESTAMP)
                    """, (article_id, tag_id))
                    print(f"✅ 关联文章 {article_id} 与标签 {tag_name}")

        conn.commit()

    except Exception as e:
        print(f"❌ 更新标签关联失败: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

    return True

def generate_test_report():
    """生成测试数据报告"""
    print("📊 生成测试数据报告...")

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    try:
        # 用户统计
        cursor.execute("SELECT role, COUNT(*) FROM users GROUP BY role")
        user_stats = cursor.fetchall()

        # 文章统计
        cursor.execute("SELECT status, COUNT(*) FROM articles GROUP BY status")
        article_stats = cursor.fetchall()

        # 标签统计
        cursor.execute("SELECT COUNT(*) FROM tags")
        tag_count = cursor.fetchone()[0]

        print("\n📈 测试数据统计:")
        print("=" * 30)
        print("👥 用户统计:")
        for role, count in user_stats:
            print(f"   {role}: {count} 个")

        print("📝 文章统计:")
        for status, count in article_stats:
            print(f"   {status}: {count} 篇")

        print(f"🏷️ 标签数量: {tag_count} 个")

        # 总计
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM articles")
        total_articles = cursor.fetchone()[0]

        print(f"\n📊 总计: {total_users} 用户, {total_articles} 文章, {tag_count} 标签")

    except Exception as e:
        print(f"❌ 生成报告失败: {e}")
    finally:
        conn.close()

def main():
    """主函数"""
    print("🧪 个人博客系统测试数据生成器")
    print("=" * 40)

    # 检查数据库路径
    print(f"数据库路径: {DATABASE_PATH}")

    success = True

    # 创建测试数据库
    if not create_test_database():
        success = False

    if success:
        # 添加测试数据
        if not add_test_users():
            success = False

        if not add_test_articles():
            success = False

        if not add_test_tags():
            success = False

        if not update_article_tags():
            success = False

        # 生成报告
        if success:
            generate_test_report()

    if success:
        print("\n🎉 测试数据生成完成！")
        print("💡 现在可以运行API测试了")
    else:
        print("\n❌ 测试数据生成失败")
        sys.exit(1)

if __name__ == "__main__":
    main()