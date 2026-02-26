# 个人博客系统后端 API

基于 FastAPI 和 SQLite 的个人博客系统后端 API。

## 🚀 功能特性

- ✅ 用户注册/登录（JWT 认证）
- ✅ 用户头像上传和管理
- ✅ 文章的完整 CRUD 操作
- ✅ 标签系统和文章搜索
- ✅ 权限控制（读者/博主/管理员）
- ✅ RESTful API 设计
- ✅ 自动生成 API 文档

## 📋 系统要求

- Python 3.8+
- SQLite 3.0+

## 🛠️ 安装和运行

### 1. 安装依赖

```bash
cd 后端文件夹
pip install -r requirements.txt
```

### 2. 确保数据库存在

确保 `../数据库初始化/blog_database.db` 文件存在。如果不存在，请先运行：

```bash
cd ../数据库初始化
python init_database_sqlite.py
```

### 3. 启动服务器

```bash
cd 后端文件夹
python main.py
```

服务器将在 `http://localhost:8000` 启动。

### 4. 访问 API 文档

打开浏览器访问：`http://localhost:8000/docs`

## ⚙️ 配置说明

### 环境变量配置

系统支持通过环境变量进行配置。复制 `.env.example` 为 `.env` 文件并根据需要修改：

```bash
cp .env.example .env
```

主要配置项：

- `HOST` / `PORT`: 服务器主机和端口
- `SECRET_KEY`: JWT 密钥（生产环境必须修改）
- `DATABASE_PATH`: 数据库文件路径
- `DEBUG`: 调试模式开关
- `ALLOWED_ORIGINS`: CORS 允许的源
- `MAX_AVATAR_SIZE`: 头像最大文件大小
- `DEFAULT_PAGE_SIZE`: 默认分页大小

### 默认配置

如果不设置环境变量，系统将使用以下默认值：

- 服务器: `http://0.0.0.0:8000`
- 数据库: `../数据库初始化/blog_database.db`
- JWT 密钥: `your-secret-key-change-in-production-please-make-it-long-and-random`
- 头像大小限制: 5MB
- 分页大小: 20 条/页

## 📁 项目结构

```
后端文件夹/
├── main.py              # 主应用文件
├── requirements.txt     # 依赖包列表
├── uploads/             # 头像上传目录
│   └── avatars/         # 用户头像存储
│       └── {user_id}/   # 按用户ID组织的头像文件
└── README.md           # 本文件
```

## 🔐 API 接口概览

### 认证接口
- `POST /auth/register` - 用户注册
- `POST /auth/login` - 用户登录

### 用户管理
- `GET /users/me` - 获取当前用户信息
- `PUT /users/me` - 更新用户信息
- `POST /users/me/avatar` - 上传头像
- `DELETE /users/me/avatar` - 删除头像

### 管理员接口
- `GET /admin/users` - 获取所有用户（管理员）
- `PUT /admin/users/{user_id}/status` - 更新用户状态（管理员）

### 文章管理
- `POST /articles` - 创建文章
- `GET /articles` - 获取文章列表
- `GET /articles/{article_id}` - 获取单篇文章
- `PUT /articles/{article_id}` - 更新文章
- `DELETE /articles/{article_id}` - 删除文章

### 标签和搜索
- `GET /tags` - 获取所有标签
- `POST /tags` - 创建标签（管理员）
- `GET /articles/search` - 搜索文章

### 系统
- `GET /health` - 健康检查

## 🔑 权限说明

### 读者 (reader)
- 可以注册/登录
- 可以查看已发布的文章
- 可以搜索文章

### 博主 (blogger)
- 继承读者所有权限
- 可以创建/编辑/删除自己的文章
- 可以管理自己文章的状态

### 管理员 (admin)
- 继承所有权限
- 可以管理所有用户
- 可以管理所有文章
- 可以创建标签

## 🖼️ 头像管理

### 存储方式
- 头像文件存储在 `uploads/avatars/{user_id}/` 目录下
- 文件名使用随机生成的 32 位十六进制字符串
- 支持格式：JPEG、PNG、GIF、WebP
- 文件大小限制：5MB

### 访问方式
- 头像 URL：`/avatars/{user_id}/{filename}`
- 例如：`http://localhost:8000/avatars/1/a1b2c3d4e5f6.png`

## 🔒 安全特性

- **密码加密**：使用 bcrypt 算法
- **JWT 认证**：无状态令牌认证
- **权限控制**：基于角色的访问控制
- **文件验证**：头像文件类型和大小验证
- **SQL 注入防护**：使用参数化查询

## 🧪 测试接口

### 1. 注册用户
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "userName": "testuser",
    "email": "test@example.com",
    "password": "password123"
  }'
```

### 2. 用户登录
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "userName": "testuser",
    "password": "password123"
  }'
```

### 3. 获取文章列表
```bash
curl -X GET "http://localhost:8000/articles" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## 🚨 注意事项

1. **生产环境部署**：
   - 修改 `SECRET_KEY` 为强密码
   - 配置 CORS 允许的域名
   - 设置适当的文件大小限制
   - 添加日志记录

2. **数据库备份**：
   - 定期备份 SQLite 数据库文件
   - 备份头像文件目录

3. **性能优化**：
   - 对于高并发，可以考虑使用连接池
   - 可以添加缓存层（如 Redis）

4. **安全加固**：
   - 使用 HTTPS
   - 实施速率限制
   - 添加输入验证

## 🐛 故障排除

### 数据库连接错误
```
确保数据库文件路径正确：../数据库初始化/blog_database.db
```

### 端口占用
```bash
# 修改端口
uvicorn main:app --host 0.0.0.0 --port 8001
```

### 权限错误
```
检查用户角色和请求的资源权限
```

## 📞 技术支持

如有问题，请检查：
- API 文档：`http://localhost:8000/docs`
- 服务器日志输出
- 数据库文件是否存在

---

**版本**：1.0.0
**最后更新**：2025-02-18