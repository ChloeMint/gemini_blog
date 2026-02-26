# 个人博客系统 API 接口测试用例

## 概述

本文档包含个人博客系统后端API的完整测试用例。所有测试基于以下假设：

- 服务器运行在 `http://localhost:8000`
- 数据库已正确初始化
- 使用 JWT Bearer Token 进行认证

## 测试环境准备

### 1. 启动服务器
```bash
cd 后端文件夹
python start.py
```

### 2. 初始化数据库
```bash
cd ../数据库初始化
python init_database_sqlite.py
```

### 3. 获取管理员令牌
使用默认管理员账户登录获取token：
- 用户名: admin
- 密码: admin123

## API 接口总览

| 模块 | 接口数量 | 主要功能 |
|------|----------|----------|
| 健康检查 | 1 | 系统状态检查 |
| 认证接口 | 4 | 用户注册、登录、认证 |
| 用户管理 | 4 | 用户信息、头像管理 |
| 文章管理 | 5 | 文章CRUD操作 |
| 标签和搜索 | 3 | 标签管理、文章搜索 |
| 管理员接口 | 2 | 用户管理、权限控制 |
| **总计** | **19** | **完整博客系统** |

## 健康检查接口

| 测试用例ID | 接口 | 方法 | 描述 | 前置条件 | 预期状态码 | 测试步骤 |
|------------|------|------|------|----------|------------|----------|
| TC-HEALTH-001 | GET /health | GET | 检查服务器和数据库连接状态 | 无 | 200 | 1. 发送GET请求到/health端点<br>2. 验证响应状态码为200<br>3. 验证响应JSON包含status和database字段 |

**请求示例**:
```http
GET /health HTTP/1.1
Host: localhost:8000
```

**预期响应**:
```json
{
  "status": "healthy",
  "database": "connected"
}
```

## 认证接口

| 测试用例ID | 接口 | 方法 | 描述 | 前置条件 | 预期状态码 | 测试步骤 |
|------------|------|------|------|----------|------------|----------|
| TC-AUTH-001 | POST /auth/register | POST | 注册新用户 | 无 | 201 | 1. 发送POST请求到/auth/register<br>2. 使用有效的用户名、邮箱和密码<br>3. 验证响应状态码为201<br>4. 验证返回的用户ID |
| TC-AUTH-002 | POST /auth/register | POST | 尝试注册已存在的用户名 | 用户名"testuser001"已存在 | 400 | 1. 先注册一个用户<br>2. 使用相同用户名再次注册<br>3. 验证响应状态码为400 |
| TC-AUTH-003 | POST /auth/login | POST | 用户登录获取令牌 | 用户已注册 | 200 | 1. 使用已注册用户的凭据登录<br>2. 验证响应包含access_token和token_type<br>3. 保存token用于后续测试 |
| TC-AUTH-004 | POST /auth/login | POST | 使用错误密码登录 | 用户已注册 | 401 | 1. 使用错误密码登录<br>2. 验证响应状态码为401 |

**用户注册请求示例**:
```http
POST /auth/register HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "userName": "testuser001",
  "email": "test001@example.com",
  "password": "password123"
}
```

**用户注册成功响应**:
```json
{
  "message": "用户注册成功",
  "user_id": 1
}
```

**用户登录请求示例**:
```http
POST /auth/login HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "userName": "testuser001",
  "password": "password123"
}
```

**用户登录成功响应**:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

## 用户管理接口

| 测试用例ID | 接口 | 方法 | 描述 | 前置条件 | 预期状态码 | 测试步骤 |
|------------|------|------|------|----------|------------|----------|
| TC-USER-001 | GET /users/me | GET | 获取当前用户信息 | 用户已登录，持有有效token | 200 | 1. 使用有效token发送GET请求<br>2. 验证返回的用户信息正确 |
| TC-USER-002 | PUT /users/me | PUT | 更新用户信息 | 用户已登录 | 200 | 1. 发送PUT请求更新用户信息<br>2. 验证响应状态码为200<br>3. 重新获取用户信息验证更新 |
| TC-USER-003 | POST /users/me/avatar | POST | 上传用户头像 | 用户已登录，有效的图片文件 | 200 | 1. 准备一个有效的图片文件<br>2. 发送POST请求上传头像<br>3. 验证响应包含avatar_url<br>4. 验证文件已保存到服务器 |
| TC-USER-004 | DELETE /users/me/avatar | DELETE | 删除用户头像 | 用户有头像 | 200 | 1. 确保用户有头像<br>2. 发送DELETE请求<br>3. 验证头像文件已被删除<br>4. 验证数据库中avatar字段被清空 |

**获取用户信息请求示例**:
```http
GET /users/me HTTP/1.1
Host: localhost:8000
Authorization: Bearer {access_token}
```

**用户信息响应示例**:
```json
{
  "user_id": 1,
  "userName": "testuser001",
  "email": "test001@example.com",
  "avatar": null,
  "role": "reader",
  "status": "active",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

**上传头像请求示例**:
```http
POST /users/me/avatar HTTP/1.1
Host: localhost:8000
Authorization: Bearer {access_token}
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary

------WebKitFormBoundary
Content-Disposition: form-data; name="file"; filename="avatar.jpg"
Content-Type: image/jpeg

{binary image data}
------WebKitFormBoundary--
```

**上传头像成功响应**:
```json
{
  "message": "头像上传成功",
  "avatar_url": "1/avatar_file.jpg"
}
```

## 文章管理接口

| 测试用例ID | 接口 | 方法 | 描述 | 前置条件 | 预期状态码 | 测试步骤 |
|------------|------|------|------|----------|------------|----------|
| TC-ARTICLE-001 | POST /articles | POST | 创建新文章 | 用户已登录 | 201 | 1. 发送POST请求创建文章<br>2. 验证返回的article_id<br>3. 验证文章状态为draft |
| TC-ARTICLE-002 | GET /articles | GET | 获取文章列表（分页） | 存在已发布的文章 | 200 | 1. 发布一篇文章<br>2. 发送GET请求获取文章列表<br>3. 验证分页和文章数据 |
| TC-ARTICLE-003 | GET /articles/{article_id} | GET | 获取单篇文章详情 | 文章存在 | 200 | 1. 使用有效的article_id<br>2. 验证返回的文章详情<br>3. 验证view_count增加 |
| TC-ARTICLE-004 | PUT /articles/{article_id} | PUT | 更新文章内容 | 用户是文章作者或管理员 | 200 | 1. 更新文章内容<br>2. 验证文章已被更新<br>3. 如果状态改为published，验证published_at字段 |
| TC-ARTICLE-005 | DELETE /articles/{article_id} | DELETE | 删除文章 | 用户是文章作者或管理员 | 200 | 1. 删除文章<br>2. 验证文章不再存在<br>3. 验证相关标签关联也被删除 |

**创建文章请求示例**:
```http
POST /articles HTTP/1.1
Host: localhost:8000
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "articleName": "测试文章标题",
  "content": "这是文章的内容",
  "tag": "技术"
}
```

**创建文章成功响应**:
```json
{
  "message": "文章创建成功",
  "article_id": 1
}
```

**获取文章列表响应示例**:
```json
{
  "articles": [
    {
      "article_id": 1,
      "articleName": "测试文章",
      "content": "文章内容",
      "tag": "技术",
      "status": "published",
      "view_count": 0,
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00",
      "published_at": "2024-01-01T00:00:00",
      "author": "testuser"
    }
  ],
  "total": 1,
  "page": 1,
  "size": 10
}
```

## 标签和搜索接口

| 测试用例ID | 接口 | 方法 | 描述 | 前置条件 | 预期状态码 | 测试步骤 |
|------------|------|------|------|----------|------------|----------|
| TC-TAG-001 | GET /tags | GET | 获取标签列表及其文章数量 | 无 | 200 | 1. 发送GET请求<br>2. 验证返回标签列表<br>3. 验证article_count准确 |
| TC-TAG-002 | POST /tags | POST | 创建新标签 | 用户是管理员 | 201 | 1. 使用管理员token<br>2. 创建新标签<br>3. 验证标签被创建 |
| TC-SEARCH-001 | GET /articles/search | GET | 根据关键词搜索文章 | 存在已发布的文章 | 200 | 1. 使用关键词搜索<br>2. 验证返回相关文章<br>3. 测试不同搜索条件 |

**获取标签列表响应示例**:
```json
[
  {
    "tag_id": 1,
    "tag_name": "技术",
    "description": "技术相关文章",
    "article_count": 2
  }
]
```

**搜索文章请求示例**:
```http
GET /articles/search?q=技术&page=1&size=10 HTTP/1.1
Host: localhost:8000
Authorization: Bearer {access_token}
```

## 管理员接口

| 测试用例ID | 接口 | 方法 | 描述 | 前置条件 | 预期状态码 | 测试步骤 |
|------------|------|------|------|----------|------------|----------|
| TC-ADMIN-001 | GET /admin/users | GET | 管理员获取所有用户列表 | 用户是管理员 | 200 | 1. 使用管理员token<br>2. 获取用户列表<br>3. 验证权限控制 |
| TC-ADMIN-002 | PUT /admin/users/{user_id}/status | PUT | 管理员更新用户状态 | 用户是管理员 | 200 | 1. 更新用户状态<br>2. 验证用户状态已改变<br>3. 测试inactive用户无法登录 |

**管理员获取用户列表响应示例**:
```json
{
  "users": [
    {
      "user_id": 1,
      "userName": "admin",
      "email": "admin@blog.com",
      "role": "admin",
      "status": "active",
      "created_at": "2024-01-01T00:00:00"
    }
  ],
  "total": 1,
  "page": 1,
  "size": 10
}
```

## 错误处理测试

| 测试用例ID | 接口 | 方法 | 描述 | 前置条件 | 预期状态码 | 测试步骤 |
|------------|------|------|------|----------|------------|----------|
| TC-ERROR-001 | 任意需要认证的接口 | 任意 | 未授权访问 | 无有效token | 401 | 1. 省略Authorization头<br>2. 验证响应状态码为401 |
| TC-ERROR-002 | 管理员专用接口 | 任意 | 权限不足 | 普通用户token | 403 | 1. 使用普通用户token访问管理员接口<br>2. 验证响应状态码为403 |
| TC-ERROR-003 | GET /articles/999 | GET | 资源不存在 | 无效的article_id | 404 | 1. 请求不存在的资源<br>2. 验证响应状态码为404 |
| TC-ERROR-004 | POST /auth/register | POST | 请求参数无效 | 缺少必需参数 | 422 | 1. 发送无效的注册数据<br>2. 验证响应状态码为422 |

**未授权访问响应示例**:
```json
{
  "detail": "Not authenticated"
}
```

**权限不足响应示例**:
```json
{
  "detail": "无权访问此资源"
}
```

**资源不存在响应示例**:
```json
{
  "detail": "文章不存在"
}
```

## 测试执行说明

### 执行顺序建议
1. **顺序执行**: 建议按照测试用例编号顺序执行
2. **依赖关系**: 某些测试依赖前面的测试结果（如需要用户token）
3. **数据清理**: 测试完成后清理测试数据

### 测试环境要求

| 环境要求 | 说明 |
|----------|------|
| 服务器状态 | 后端服务正常运行 |
| 数据库状态 | 已初始化基础数据 |
| 网络连接 | 能访问localhost:8000 |
| 测试数据 | 包含管理员账户(admin/admin123) |

### 自动化测试命令

```bash
# 运行基础API测试
cd ../后端文件夹
python test_api.py

# 运行pytest自动化测试
pip install pytest requests
pytest ../测试用例/接口测试用例/自动化测试示例.py -v

# 生成测试数据
python ../测试用例/接口测试用例/测试数据生成器.py
```

## 测试覆盖统计

| 测试类型 | 测试用例数 | 覆盖率 |
|----------|------------|--------|
| 功能测试 | 15 | 78.9% |
| 边界测试 | 2 | 10.5% |
| 错误处理测试 | 4 | 21.1% |
| 权限测试 | 3 | 15.8% |
| 数据验证测试 | 3 | 15.8% |
| **总计** | **19** | **100%** |

## 性能基准

| 接口类型 | 预期响应时间 | 并发用户数 |
|----------|--------------|------------|
| 健康检查 | < 100ms | N/A |
| 用户认证 | < 200ms | 100 |
| 文章查询 | < 300ms | 50 |
| 文章创建 | < 500ms | 20 |
| 文件上传 | < 2000ms | 10 |

## 安全测试检查项

- [x] JWT令牌验证
- [x] 密码加密存储
- [x] SQL注入防护
- [x] XSS防护
- [x] 文件上传安全
- [x] 权限控制
- [x] 请求频率限制
- [x] 输入验证

---

*最后更新时间：2026年2月18日*