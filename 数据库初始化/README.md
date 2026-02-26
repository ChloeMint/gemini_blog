# 数据库快速开始指南

## 📌 目录结构

```
数据库初始化/
├── blog_database.sql          # ✅ SQL 初始化脚本（推荐）
├── init_database.py           # ✅ Python ORM 脚本
├── 数据库设计文档.md           # ✅ 详细文档
└── README.md                  # 📖 本文件
```

---

## 🚀 快速初始化（3种方式）

### 方式一：SQL 脚本（最简单）⭐ 推荐

#### 前置条件
```
MySQL 已安装且运行中
MySQL 默认端口：3306
默认用户：root
```

#### 执行步骤

**第一步：打开终端**
```terminal
# Windows PowerShell 或 CMD
# macOS/Linux 终端
```

**第二步：导入 SQL 脚本**
```bash
# 方法一：直接导入（需输入密码）
mysql -u root -p < blog_database.sql

# 方法二：指定主机和端口
mysql -h localhost -P 3306 -u root -p < blog_database.sql

# 方法三：指定密码（不推荐，密码暴露）
mysql -u root -pYourPassword < blog_database.sql
```

**第三步：验证**
```bash
mysql -u root -p
# 输入密码后，执行：
mysql> USE personal_blog_db;
mysql> SHOW TABLES;
# 应该看到 11 张表
```

---

### 方式二：Python ORM（推荐用于 Python 项目）

#### 前置条件
```bash
Python 3.7+
pip 包管理器
```

#### 安装依赖
```bash
cd 数据库初始化
pip install sqlalchemy pymysql
```

#### 执行脚本
```python
# 方式1：直接执行脚本
python init_database.py

# 方式2：在 Python 代码中使用
from init_database import init_database

# 初始化数据库（根据你的 MySQL 信息修改）
DATABASE_URL = "mysql+pymysql://root:password@localhost:3306/personal_blog_db"
init_database(DATABASE_URL)
```

#### 配置说明
修改 `init_database.py` 最后一行：
```python
database_url = "mysql+pymysql://用户名:密码@主机:端口/数据库名"
# 示例
database_url = "mysql+pymysql://root:123456@localhost:3306/personal_blog_db"
```

---

### 方式三：GUI 工具（无需命令行）

#### 推荐工具
- **Navicat Premium**
- **MySQL Workbench**（免费）
- **DataGrip**（付费）

#### 步骤
1. 打开 MySQL 工具，连接到 MySQL 服务器
2. new → Query File
3. 复制 `blog_database.sql` 全部内容
4. 粘贴到查询编辑器
5. 点击执行（Run）按钮

---

## 📊 数据库结构概览

初始化后将创建 **11 张表**：

### 用户管理（1张）
| 表名 | 说明 |
|------|------|
| users | 用户信息（支持 JWT 认证、bcrypt 密码） |

### 内容管理（2张）
| 表名 | 说明 |
|------|------|
| articles | 文章（支持全文搜索、Markdown） |
| pages | 页面（如：关于我、友情链接） |

### 互动模块（4张）
| 表名 | 说明 |
|------|------|
| comments | 评论（支持嵌套评论树） |
| likes | 点赞（文章和评论） |
| reports | 举报（违规内容举报） |
| notifications | 通知（评论回复、点赞等） |

### 搜索推荐（4张）
| 表名 | 说明 |
|------|------|
| tags | 标签 |
| article_tags | 文章-标签关联（多对多） |
| search_history | 搜索历史（用于分析） |
| article_recommendations | 相关文章推荐 |

---

## 🔧 常见配置

### 1. 修改 MySQL 连接信息

**SQL 脚本使用**（编辑 `blog_database.sql` 第一行）：
```sql
-- 如果要改数据库名称
CREATE DATABASE IF NOT EXISTS your_database_name CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE your_database_name;
```

**Python 脚本使用**（编辑 `init_database.py` 最后一行）：
```python
# 修改这行
database_url = "mysql+pymysql://root:password@localhost:3306/personal_blog_db"

# 参数说明：
# root → MySQL 用户名
# password → MySQL 密码（默认为空则改为）
# localhost → MySQL 主机（本地为 localhost，远程为 IP 地址）
# 3306 → MySQL 端口（默认 3306）
# personal_blog_db → 数据库名
```

### 2. 修改字符集（如使用非中文）

```sql
-- 改为 UTF8（不支持某些特殊符号）
COLLATE utf8_general_ci

-- 改为 latin1（英文环境）
COLLATE latin1_swedish_ci
```

### 3. 修改表名前缀

搜索替换 `blog_` 前缀（当前没有前缀）：
```python
# 如改为 blog_users, blog_articles 等
```

---

## ✅ 初始化检查清单

完成后验证：

```bash
# 1. 检查数据库
mysql -u root -p personal_blog_db
mysql> SHOW TABLES;

# 应该输出以下 11 张表：
# +------------------------------+
# | Tables_in_personal_blog_db   |
# +------------------------------+
# | article_recommendations      |
# | article_tags                 |
# | articles                     |
# | comments                     |
# | likes                        |
# | notifications                |
# | pages                        |
# | reports                      |
# | search_history               |
# | tags                         |
# | users                        |
# +------------------------------+

# 2. 检查表结构
mysql> DESC users;
mysql> DESC articles;
mysql> DESC comments;

# 3. 检查索引
mysql> SHOW INDEX FROM articles;
```

---

## 🔐 安全建议

### 密码安全
```python
# ✅ 使用 bcrypt 加密密码（已在设计中体现）
import bcrypt

# 注册时
password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12))

# 登录时
is_valid = bcrypt.checkpw(input_password.encode('utf-8'), stored_hash)
```

### SQL 注入防护
```python
# ✅ 使用 ORM 或参数化查询
user = session.query(User).filter(User.username == username).first()

# ❌ 不要拼接 SQL
user = session.query(User).filter(f"username = '{username}'").first()
```

### 权限管理
```sql
-- 为应用创建专用数据库用户（不使用 root）
CREATE USER 'blog_user'@'localhost' IDENTIFIED BY 'strong_password';
GRANT ALL PRIVILEGES ON personal_blog_db.* TO 'blog_user'@'localhost';
FLUSH PRIVILEGES;
```

---

## 📝 默认数据（可选）

初始化后数据库为空。可添加测试数据：

```python
from init_database import get_session, User, Article, Tag
import bcrypt

session = get_session("mysql+pymysql://root:password@localhost:3306/personal_blog_db")

# 1. 创建管理员用户
admin = User(
    username='admin',
    email='admin@blog.com',
    password_hash=bcrypt.hashpw(b'admin123', bcrypt.gensalt(rounds=12)),
    nickname='管理员',
    role='admin',
    status='active'
)

# 2. 创建标签
tag_python = Tag(name='Python', slug='python', description='Python编程')
tag_web = Tag(name='Web开发', slug='web-dev', description='Web开发相关')

# 3. 保存到数据库
session.add(admin)
session.add(tag_python)
session.add(tag_web)
session.commit()

print("✓ 默认数据创建成功")
```

---

## 🐛 常见问题排查

### 问题1: "Can't connect to MySQL server"
**原因**：MySQL 未启动或连接信息错误  
**解决**：
```bash
# 启动 MySQL（不同系统）
# Windows: net start MySQL80
# macOS: brew services start mysql
# Linux: sudo systemctl start mysql
```

### 问题2: "Access denied for user 'root'@'localhost'"
**原因**：密码错误或未设置密码  
**解决**：
```bash
# 如果没有设置密码
mysql -u root < blog_database.sql

# 如果已设置密码
mysql -u root -p < blog_database.sql
```

### 问题3: "Database 'personal_blog_db' already exists"
**原因**：数据库已存在  
**解决**：
```sql
-- 删除后重建（会丢失数据）
DROP DATABASE personal_blog_db;
-- 然后重新运行脚本
```

### 问题4: Python 导入报错 "ModuleNotFoundError"
**原因**：未安装依赖  
**解决**：
```bash
pip install sqlalchemy pymysql
```

---

## 📚 后续步骤

1. **开发后端 API**
   - 使用 Flask/FastAPI 连接这个数据库
   - 参考 `数据库设计文档.md` 中的查询示例

2. **开发前端**
   - 设计用户界面
   - 调用后端 API

3. **数据库维护**
   - 定期备份
   - 监控性能
   - 优化慢查询

---

## 📞 技术支持

如有问题，请参考：
- 📖 [数据库设计文档](数据库设计文档.md) - 详细设计说明
- 💻 [SQLAlchemy 官方文档](https://docs.sqlalchemy.org/)
- 🔍 [MySQL 官方文档](https://dev.mysql.com/doc/)

---

**最后更新**：2025-02-17  
**版本**：1.0
