"""
个人博客系统 SQLite 数据库初始化脚本
"""

import sqlite3
import os
from datetime import datetime
import enum

# ========== 枚举类型定义 ==========

class UserRole(enum.Enum):
    """用户角色枚举"""
    ADMIN = "admin"
    BLOGGER = "blogger"
    READER = "reader"

class UserStatus(enum.Enum):
    """用户状态枚举"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    BANNED = "banned"

class ArticleStatus(enum.Enum):
    """文章状态枚举"""
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"

# ========== 数据库初始化函数 ==========

def init_sqlite_database(db_path="blog_database.db"):
    """
    初始化 SQLite 数据库

    Args:
        db_path: 数据库文件路径

    Returns:
        sqlite3.Connection: 数据库连接对象
    """
    print(f"🔄 正在初始化 SQLite 数据库: {db_path}")

    # 确保目录存在
    db_dir = os.path.dirname(db_path)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)
        print(f"✓ 创建目录: {db_dir}")

    # 连接数据库（如果不存在会自动创建）
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")  # 启用外键约束

    try:
        cursor = conn.cursor()

        # 创建用户表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                userName TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                avatar TEXT,
                role TEXT DEFAULT 'reader' CHECK (role IN ('admin', 'blogger', 'reader')),
                status TEXT DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'banned')),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(userName, email)
            )
        ''')

        # 创建文章表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                article_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                articleName TEXT NOT NULL,
                content TEXT NOT NULL,
                tag TEXT,
                status TEXT DEFAULT 'draft' CHECK (status IN ('draft', 'published', 'archived')),
                view_count INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                published_at DATETIME,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            )
        ''')

        # 创建标签表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tags (
                tag_id INTEGER PRIMARY KEY AUTOINCREMENT,
                tag_name TEXT UNIQUE NOT NULL,
                description TEXT,
                article_count INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 创建文章-标签关联表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS article_tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER NOT NULL,
                tag_id INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (article_id) REFERENCES articles(article_id) ON DELETE CASCADE,
                FOREIGN KEY (tag_id) REFERENCES tags(tag_id) ON DELETE CASCADE,
                UNIQUE(article_id, tag_id)
            )
        ''')

        # 创建相关文章推荐表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS article_recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER NOT NULL,
                recommended_article_id INTEGER NOT NULL,
                score REAL DEFAULT 0.0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (article_id) REFERENCES articles(article_id) ON DELETE CASCADE,
                FOREIGN KEY (recommended_article_id) REFERENCES articles(article_id) ON DELETE CASCADE,
                UNIQUE(article_id, recommended_article_id)
            )
        ''')

        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_userName ON users(userName)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_status ON users(status)')

        cursor.execute('CREATE INDEX IF NOT EXISTS idx_articles_user_id ON articles(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_articles_status ON articles(status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_articles_published_at ON articles(published_at)')

        cursor.execute('CREATE INDEX IF NOT EXISTS idx_tags_tag_name ON tags(tag_name)')

        cursor.execute('CREATE INDEX IF NOT EXISTS idx_article_tags_article_id ON article_tags(article_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_article_tags_tag_id ON article_tags(tag_id)')

        cursor.execute('CREATE INDEX IF NOT EXISTS idx_recommendations_score ON article_recommendations(score)')

        # 插入默认管理员用户
        cursor.execute('''
            INSERT OR IGNORE INTO users (userName, email, password, avatar, role, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', ('admin', 'admin@blog.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPjYQmLxEJnOy', None, 'admin', 'active'))

        # 插入默认标签
        default_tags = [
            ('技术', '技术相关文章'),
            ('生活', '生活随笔'),
            ('教程', '教程指南'),
            ('分享', '经验分享')
        ]
        for tag_name, description in default_tags:
            cursor.execute('''
                INSERT OR IGNORE INTO tags (tag_name, description)
                VALUES (?, ?)
            ''', (tag_name, description))

        # 创建视图
        cursor.execute('''
            CREATE VIEW IF NOT EXISTS hot_articles AS
            SELECT
                a.article_id,
                a.articleName,
                a.user_id,
                u.userName,
                a.view_count,
                a.created_at,
                a.published_at,
                (a.view_count * 0.5 + CASE WHEN a.published_at IS NOT NULL
                    THEN (julianday('now') - julianday(a.published_at)) * -0.1
                    ELSE 0 END) AS score
            FROM articles a
            JOIN users u ON a.user_id = u.user_id
            WHERE a.status = 'published'
            ORDER BY score DESC
        ''')

        cursor.execute('''
            CREATE VIEW IF NOT EXISTS tag_stats AS
            SELECT
                t.tag_id,
                t.tag_name,
                t.description,
                COUNT(at.article_id) AS article_count
            FROM tags t
            LEFT JOIN article_tags at ON t.tag_id = at.tag_id
            GROUP BY t.tag_id, t.tag_name, t.description
            ORDER BY article_count DESC
        ''')

        # 创建触发器
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS update_users_timestamp
                AFTER UPDATE ON users
                FOR EACH ROW
                WHEN NEW.updated_at = OLD.updated_at
            BEGIN
                UPDATE users SET updated_at = CURRENT_TIMESTAMP WHERE user_id = NEW.user_id;
            END
        ''')

        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS update_articles_timestamp
                AFTER UPDATE ON articles
                FOR EACH ROW
                WHEN NEW.updated_at = OLD.updated_at
            BEGIN
                UPDATE articles SET updated_at = CURRENT_TIMESTAMP WHERE article_id = NEW.article_id;
            END
        ''')

        conn.commit()
        print("✓ 数据库表结构创建完成")
        print("✓ 默认数据已插入")

        # 验证数据库
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        table_names = [table[0] for table in tables if not table[0].startswith('sqlite_')]
        print(f"✓ 创建的表: {', '.join(table_names)}")

        # 检查默认用户
        cursor.execute("SELECT userName, role FROM users WHERE userName = 'admin'")
        admin_user = cursor.fetchone()
        if admin_user:
            print(f"✓ 默认管理员用户: {admin_user[0]} (角色: {admin_user[1]})")

        # 检查默认标签
        cursor.execute("SELECT COUNT(*) FROM tags")
        tag_count = cursor.fetchone()[0]
        print(f"✓ 默认标签数量: {tag_count}")

        return conn

    except Exception as e:
        conn.rollback()
        print(f"❌ 初始化数据库失败: {e}")
        conn.close()
        return None

def create_sample_data(conn):
    """
    创建示例数据（可选）

    Args:
        conn: 数据库连接对象
    """
    try:
        cursor = conn.cursor()

        # 获取管理员用户ID
        cursor.execute("SELECT user_id FROM users WHERE userName = 'admin'")
        admin_result = cursor.fetchone()
        if not admin_result:
            print("❌ 未找到管理员用户")
            return

        admin_id = admin_result[0]

        # 创建示例文章
        sample_articles = [
            ("欢迎使用个人博客系统", "这是您的第一篇文章！在这里分享您的想法和经验。", "欢迎,博客"),
            ("技术分享：Python入门", "Python 是一种简单易学的编程语言，非常适合初学者入门。", "Python,编程,教程"),
            ("生活随笔：读书笔记", "最近读了几本不错的书，分享一下心得体会。", "读书,生活,分享")
        ]

        for title, content, tags in sample_articles:
            # 插入文章
            cursor.execute("""
                INSERT INTO articles (user_id, articleName, content, tag, status, published_at)
                VALUES (?, ?, ?, ?, 'published', ?)
            """, (admin_id, title, content, tags, datetime.now().isoformat()))

            article_id = cursor.lastrowid

            # 处理标签
            tag_list = [tag.strip() for tag in tags.split(',')]
            for tag_name in tag_list:
                # 检查标签是否存在，不存在则创建
                cursor.execute("SELECT tag_id FROM tags WHERE tag_name = ?", (tag_name,))
                tag_result = cursor.fetchone()

                if tag_result:
                    tag_id = tag_result[0]
                else:
                    cursor.execute("INSERT INTO tags (tag_name) VALUES (?)", (tag_name,))
                    tag_id = cursor.lastrowid

                # 关联文章和标签
                cursor.execute("INSERT OR IGNORE INTO article_tags (article_id, tag_id) VALUES (?, ?)",
                             (article_id, tag_id))

        conn.commit()
        print("✓ 示例数据创建完成")

    except Exception as e:
        conn.rollback()
        print(f"❌ 创建示例数据失败: {e}")

# ========== 权限检查工具类 ==========

class PermissionChecker:
    """权限检查工具类"""

    @staticmethod
    def can_create_article(user_role):
        """检查用户是否可以创建文章"""
        return user_role in [UserRole.ADMIN.value, UserRole.BLOGGER.value]

    @staticmethod
    def can_edit_article(user_role, user_id, article_user_id):
        """检查用户是否可以编辑文章"""
        return user_role == UserRole.ADMIN.value or \
               (user_role == UserRole.BLOGGER.value and user_id == article_user_id)

    @staticmethod
    def can_delete_article(user_role, user_id, article_user_id):
        """检查用户是否可以删除文章"""
        return PermissionChecker.can_edit_article(user_role, user_id, article_user_id)

    @staticmethod
    def can_manage_users(user_role):
        """检查用户是否可以管理用户"""
        return user_role == UserRole.ADMIN.value

    @staticmethod
    def can_ban_users(user_role):
        """检查用户是否可以封禁用户"""
        return user_role == UserRole.ADMIN.value

    @staticmethod
    def can_view_drafts(user_role, user_id, article_user_id):
        """检查用户是否可以查看草稿"""
        return user_role == UserRole.ADMIN.value or \
               (user_role == UserRole.BLOGGER.value and user_id == article_user_id)

# ========== 数据库操作辅助函数 ==========

def get_user_by_username(conn, username):
    """
    根据用户名获取用户信息

    Args:
        conn: 数据库连接
        username: 用户名

    Returns:
        dict or None: 用户信息字典
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT user_id, userName, email, password, role, status, created_at, updated_at
        FROM users WHERE userName = ? AND status = 'active'
    """, (username,))

    row = cursor.fetchone()
    if row:
        return {
            'user_id': row[0],
            'userName': row[1],
            'email': row[2],
            'password': row[3],
            'role': row[4],
            'status': row[5],
            'created_at': row[6],
            'updated_at': row[7]
        }
    return None

def get_articles_by_user(conn, user_id, include_drafts=False):
    """
    获取用户的文章列表

    Args:
        conn: 数据库连接
        user_id: 用户ID
        include_drafts: 是否包含草稿

    Returns:
        list: 文章列表
    """
    cursor = conn.cursor()

    if include_drafts:
        cursor.execute("""
            SELECT article_id, articleName, content, tag, status, view_count, created_at, published_at
            FROM articles WHERE user_id = ? ORDER BY updated_at DESC
        """, (user_id,))
    else:
        cursor.execute("""
            SELECT article_id, articleName, content, tag, status, view_count, created_at, published_at
            FROM articles WHERE user_id = ? AND status = 'published' ORDER BY published_at DESC
        """, (user_id,))

    articles = []
    for row in cursor.fetchall():
        articles.append({
            'article_id': row[0],
            'articleName': row[1],
            'content': row[2],
            'tag': row[3],
            'status': row[4],
            'view_count': row[5],
            'created_at': row[6],
            'published_at': row[7]
        })

    return articles

def get_published_articles(conn, limit=20, offset=0):
    """
    获取已发布的文章列表

    Args:
        conn: 数据库连接
        limit: 限制数量
        offset: 偏移量

    Returns:
        list: 文章列表
    """
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.article_id, a.articleName, a.content, a.tag, a.view_count, a.created_at, a.published_at,
               u.userName
        FROM articles a
        JOIN users u ON a.user_id = u.user_id
        WHERE a.status = 'published'
        ORDER BY a.published_at DESC
        LIMIT ? OFFSET ?
    """, (limit, offset))

    articles = []
    for row in cursor.fetchall():
        articles.append({
            'article_id': row[0],
            'articleName': row[1],
            'content': row[2],
            'tag': row[3],
            'view_count': row[4],
            'created_at': row[5],
            'published_at': row[6],
            'author': row[7]
        })

    return articles

# ========== 主函数 ==========

if __name__ == "__main__":
    print("🗄️  个人博客系统 SQLite 数据库初始化")
    print("=" * 40)

    # 初始化数据库
    db_path = "blog_database.db"
    conn = init_sqlite_database(db_path)

    if conn:
        print(f"\n✅ 数据库初始化成功: {db_path}")

        # 可选：创建示例数据
        create_sample = input("\n❓ 是否创建示例数据？(y/N): ").lower().strip()
        if create_sample == 'y':
            create_sample_data(conn)
        else:
            print("ℹ️  跳过示例数据创建")

        # 显示数据库信息
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM articles")
        article_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM tags")
        tag_count = cursor.fetchone()[0]

        print("\n📊 数据库统计:")
        print(f"   👥 用户数量: {user_count}")
        print(f"   📝 文章数量: {article_count}")
        print(f"   🏷️  标签数量: {tag_count}")

        conn.close()
        print("\n🎉 初始化完成！您现在可以使用 blog_database.db 文件了.")
        print("❌ 数据库初始化失败")
        exit(1)