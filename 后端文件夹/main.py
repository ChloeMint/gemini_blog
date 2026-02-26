# 个人博客系统后端API
# 使用 FastAPI 框架

from fastapi import FastAPI, HTTPException, Depends, File, UploadFile, Form, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import os
from datetime import datetime, timedelta
import jwt
import bcrypt
from typing import List, Optional
from pydantic import BaseModel, EmailStr
import shutil
import secrets

# 导入配置
from config import *

# ========== FastAPI 应用初始化 ==========

app = FastAPI(
    title="个人博客系统 API",
    description="基于 FastAPI 和 SQLite 的个人博客系统后端 API",
    version="1.0.0"
)

# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# ========== 数据库连接 ==========

def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(DATABASE_PATH, timeout=SQLITE_TIMEOUT, check_same_thread=SQLITE_CHECK_SAME_THREAD)
    conn.row_factory = sqlite3.Row  # 启用行工厂
    return conn

# ========== Pydantic 模型 ==========

class UserBase(BaseModel):
    userName: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    userName: str
    password: str

class UserResponse(UserBase):
    user_id: int
    avatar: Optional[str] = None
    role: str
    status: str
    created_at: str
    updated_at: str

class ArticleBase(BaseModel):
    articleName: str
    content: str
    tag: Optional[str] = None
    status: str = "draft"

class ArticleCreate(ArticleBase):
    pass

class ArticleUpdate(BaseModel):
    articleName: Optional[str] = None
    content: Optional[str] = None
    tag: Optional[str] = None
    status: Optional[str] = None

class ArticleResponse(ArticleBase):
    article_id: int
    user_id: int
    author: str
    view_count: int
    created_at: str
    updated_at: str

class TagResponse(BaseModel):
    tag_id: int
    tag_name: str
    description: Optional[str] = None
    article_count: int
    created_at: str

# ========== 认证相关 ==========

security = HTTPBearer()

def create_access_token(data: dict):
    """创建访问令牌"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    """验证令牌"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="令牌已过期")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="无效的令牌")

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """获取当前用户"""
    token = credentials.credentials
    payload = verify_token(token)

    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (payload["user_id"],))
        user = cursor.fetchone()
        if not user:
            raise HTTPException(status_code=401, detail="用户不存在")

        user_dict = dict(user)
        return user_dict
    finally:
        conn.close()

def check_permission(current_user: dict, resource_user_id: int = None):
    """检查权限"""
    if current_user["role"] == "admin":
        return  # 管理员有所有权限

    if current_user["role"] == "blogger":
        if resource_user_id and resource_user_id != current_user["user_id"]:
            raise HTTPException(status_code=403, detail="无权访问此资源")
        return

    # 读者权限检查
    raise HTTPException(status_code=403, detail="权限不足")

# ========== 健康检查 ==========

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# ========== 用户管理接口 ==========

@app.post("/register", response_model=UserResponse)
async def register(user: UserCreate):
    """用户注册"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        # 检查用户名是否已存在
        cursor.execute("SELECT user_id FROM users WHERE userName = ?", (user.userName,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="用户名已存在")

        # 检查邮箱是否已存在
        cursor.execute("SELECT user_id FROM users WHERE email = ?", (user.email,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="邮箱已被注册")

        # 加密密码
        hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), bcrypt.gensalt(BCRYPT_ROUNDS))

        # 创建用户
        cursor.execute("""
            INSERT INTO users (userName, email, password, role, status, created_at, updated_at)
            VALUES (?, ?, ?, 'reader', 'active', ?, ?)
        """, (
            user.userName,
            user.email,
            hashed_password.decode('utf-8'),
            datetime.utcnow().isoformat(),
            datetime.utcnow().isoformat()
        ))

        user_id = cursor.lastrowid
        conn.commit()

        # 返回用户信息
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        new_user = cursor.fetchone()

        return UserResponse(**dict(new_user))

    finally:
        conn.close()

@app.post("/login")
async def login(user_credentials: UserLogin):
    """用户登录"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM users WHERE userName = ?", (user_credentials.userName,))
        user = cursor.fetchone()

        if not user:
            raise HTTPException(status_code=401, detail="用户名或密码错误")

        user_dict = dict(user)

        # 验证密码
        if not bcrypt.checkpw(user_credentials.password.encode('utf-8'), user_dict["password"].encode('utf-8')):
            raise HTTPException(status_code=401, detail="用户名或密码错误")

        # 检查用户状态
        if user_dict["status"] != "active":
            raise HTTPException(status_code=403, detail="账户已被禁用")

        # 创建访问令牌
        access_token = create_access_token({"user_id": user_dict["user_id"]})

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": UserResponse(**user_dict)
        }

    finally:
        conn.close()

@app.get("/users/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """获取当前用户信息"""
    return UserResponse(**current_user)

@app.put("/users/me", response_model=UserResponse)
async def update_user(
    email: Optional[EmailStr] = Form(None),
    avatar: Optional[UploadFile] = File(None),
    current_user: dict = Depends(get_current_user)
):
    """更新用户信息"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        update_fields = []
        update_values = []

        if email:
            # 检查邮箱是否已被其他用户使用
            cursor.execute("SELECT user_id FROM users WHERE email = ? AND user_id != ?", (email, current_user["user_id"]))
            if cursor.fetchone():
                raise HTTPException(status_code=400, detail="邮箱已被其他用户使用")
            update_fields.append("email = ?")
            update_values.append(email)

        avatar_filename = None
        if avatar:
            # 验证文件类型
            if avatar.content_type not in ALLOWED_AVATAR_TYPES:
                raise HTTPException(status_code=400, detail="不支持的文件类型")

            # 验证文件大小
            file_content = await avatar.read()
            if len(file_content) > MAX_AVATAR_SIZE:
                raise HTTPException(status_code=400, detail=f"文件大小超过限制 {MAX_AVATAR_SIZE} 字节")

            # 生成文件名
            file_extension = avatar.filename.split('.')[-1]
            avatar_filename = f"{secrets.token_hex(AVATAR_FILENAME_LENGTH)}.{file_extension}"

            # 保存文件
            avatar_path = AVATAR_DIR / avatar_filename
            with open(avatar_path, "wb") as f:
                f.write(file_content)

            update_fields.append("avatar = ?")
            update_values.append(avatar_filename)

        if not update_fields:
            raise HTTPException(status_code=400, detail="没有提供要更新的字段")

        # 更新用户
        update_fields.append("updated_at = ?")
        update_values.extend([datetime.utcnow().isoformat(), current_user["user_id"]])

        query = f"UPDATE users SET {', '.join(update_fields)} WHERE user_id = ?"
        cursor.execute(query, update_values)
        conn.commit()

        # 返回更新后的用户信息
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (current_user["user_id"],))
        updated_user = cursor.fetchone()

        return UserResponse(**dict(updated_user))

    finally:
        conn.close()

# ========== 文章管理接口 ==========

@app.get("/articles", response_model=List[ArticleResponse])
async def get_articles(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None, regex="^(draft|published|archived)$"),
    tag: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """获取文章列表"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        query_conditions = []
        query_params = []

        # 权限控制：读者只能看已发布文章，博主能看自己的所有文章，管理员能看所有文章
        if current_user["role"] == "reader":
            query_conditions.append("a.status = 'published'")
        elif current_user["role"] == "blogger":
            query_conditions.append("(a.status = 'published' OR a.user_id = ?)")
            query_params.append(current_user["user_id"])
        # 管理员可以看所有文章，不需要额外条件

        if status:
            query_conditions.append("a.status = ?")
            query_params.append(status)

        # 标签筛选
        if tag:
            query_conditions.append("t.tag_name = ?")
            query_params.append(tag)

        where_clause = " AND ".join(query_conditions) if query_conditions else "1=1"

        # 如果有标签筛选，需要JOIN article_tags 和 tags
        join_clause = ""
        if tag:
            join_clause = """
                JOIN article_tags at ON a.article_id = at.article_id
                JOIN tags t ON at.tag_id = t.tag_id
            """

        query = f"""
            SELECT DISTINCT a.*, u.userName as author
            FROM articles a
            JOIN users u ON a.user_id = u.user_id
            {join_clause}
            WHERE {where_clause}
            ORDER BY a.updated_at DESC
            LIMIT ? OFFSET ?
        """
        query_params.extend([limit, skip])

        cursor.execute(query, query_params)
        articles = [ArticleResponse(**dict(row)) for row in cursor.fetchall()]

        return articles

    finally:
        conn.close()

@app.get("/public/articles", response_model=List[ArticleResponse])
async def get_public_articles(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    q: Optional[str] = Query(None),
    tag: Optional[str] = Query(None)
):
    """获取公开文章列表"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        query_conditions = ["a.status = 'published'"]
        query_params = []

        # 标签筛选
        if tag:
            query_conditions.append("t.tag_name = ?")
            query_params.append(tag)

        # 搜索条件
        if q:
            query_conditions.append("(a.articleName LIKE ? OR a.content LIKE ?)")
            query_params.extend([f"%{q}%", f"%{q}%"])

        where_clause = " AND ".join(query_conditions) if query_conditions else "1=1"

        # 如果有标签筛选，需要JOIN article_tags 和 tags
        join_clause = ""
        if tag:
            join_clause = """
                JOIN article_tags at ON a.article_id = at.article_id
                JOIN tags t ON at.tag_id = t.tag_id
            """

        query = f"""
            SELECT DISTINCT a.*, u.userName as author
            FROM articles a
            JOIN users u ON a.user_id = u.user_id
            {join_clause}
            WHERE {where_clause}
            ORDER BY a.updated_at DESC
            LIMIT ? OFFSET ?
        """
        query_params.extend([limit, skip])

        cursor.execute(query, query_params)
        articles = [ArticleResponse(**dict(row)) for row in cursor.fetchall()]

        return articles

    finally:
        conn.close()

@app.get("/articles/{article_id}", response_model=ArticleResponse)
async def get_article(
    article_id: int,
    current_user: dict = Depends(get_current_user)
):
    """获取单篇文章"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT a.*, u.userName as author
            FROM articles a
            JOIN users u ON a.user_id = u.user_id
            WHERE a.article_id = ?
        """, (article_id,))

        article = cursor.fetchone()
        if not article:
            raise HTTPException(status_code=404, detail="文章不存在")

        article_dict = dict(article)

        # 权限检查
        if current_user["role"] == "reader" and article_dict["status"] != "published":
            raise HTTPException(status_code=403, detail="无权查看此文章")

        if current_user["role"] == "blogger" and article_dict["status"] != "published" and article_dict["user_id"] != current_user["user_id"]:
            raise HTTPException(status_code=403, detail="无权查看此文章")

        # 增加浏览次数（如果是已发布文章）
        if article_dict["status"] == "published":
            cursor.execute("UPDATE articles SET view_count = view_count + 1 WHERE article_id = ?",
                          (article_id,))
            conn.commit()
            article_dict["view_count"] += 1

        return ArticleResponse(**article_dict)

    finally:
        conn.close()

@app.get("/public/articles/{article_id}", response_model=ArticleResponse)
async def get_public_article(article_id: int):
    """获取公开单篇文章"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT a.*, u.userName as author
            FROM articles a
            JOIN users u ON a.user_id = u.user_id
            WHERE a.article_id = ? AND a.status = 'published'
        """, (article_id,))

        article = cursor.fetchone()
        if not article:
            raise HTTPException(status_code=404, detail="文章不存在或未发布")

        article_dict = dict(article)

        # 增加浏览次数
        cursor.execute("UPDATE articles SET view_count = view_count + 1 WHERE article_id = ?",
                      (article_id,))
        conn.commit()
        article_dict["view_count"] += 1

        return ArticleResponse(**article_dict)

    finally:
        conn.close()

@app.post("/articles", response_model=ArticleResponse)
async def create_article(
    article: ArticleCreate,
    current_user: dict = Depends(get_current_user)
):
    """创建文章"""
    check_permission(current_user)

    conn = get_db()
    cursor = conn.cursor()

    try:
        # 创建文章
        cursor.execute("""
            INSERT INTO articles (user_id, articleName, content, tag, status, view_count, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, 0, ?, ?)
        """, (
            current_user["user_id"],
            article.articleName,
            article.content,
            article.tag,
            article.status,
            datetime.utcnow().isoformat(),
            datetime.utcnow().isoformat()
        ))

        article_id = cursor.lastrowid

        # 如果有标签，添加到 article_tags 表
        if article.tag:
            # 查找或创建标签
            cursor.execute("SELECT tag_id FROM tags WHERE tag_name = ?", (article.tag,))
            tag_row = cursor.fetchone()

            if tag_row:
                tag_id = tag_row["tag_id"]
            else:
                cursor.execute("""
                    INSERT INTO tags (tag_name, created_at)
                    VALUES (?, ?)
                """, (article.tag, datetime.utcnow().isoformat()))
                tag_id = cursor.lastrowid

            # 添加文章标签关联
            cursor.execute("""
                INSERT INTO article_tags (article_id, tag_id)
                VALUES (?, ?)
            """, (article_id, tag_id))

        conn.commit()

        # 返回创建的文章
        cursor.execute("""
            SELECT a.*, u.userName as author
            FROM articles a
            JOIN users u ON a.user_id = u.user_id
            WHERE a.article_id = ?
        """, (article_id,))

        new_article = cursor.fetchone()
        return ArticleResponse(**dict(new_article))

    finally:
        conn.close()

@app.put("/articles/{article_id}", response_model=ArticleResponse)
async def update_article(
    article_id: int,
    article_update: ArticleUpdate,
    current_user: dict = Depends(get_current_user)
):
    """更新文章"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        # 检查文章是否存在
        cursor.execute("SELECT user_id FROM articles WHERE article_id = ?", (article_id,))
        article = cursor.fetchone()
        if not article:
            raise HTTPException(status_code=404, detail="文章不存在")

        check_permission(current_user, article["user_id"])

        # 更新文章
        update_fields = []
        update_values = []

        if article_update.articleName is not None:
            update_fields.append("articleName = ?")
            update_values.append(article_update.articleName)

        if article_update.content is not None:
            update_fields.append("content = ?")
            update_values.append(article_update.content)

        if article_update.tag is not None:
            update_fields.append("tag = ?")
            update_values.append(article_update.tag)

        if article_update.status is not None:
            update_fields.append("status = ?")
            update_values.append(article_update.status)

        if not update_fields:
            raise HTTPException(status_code=400, detail="没有提供要更新的字段")

        update_fields.append("updated_at = ?")
        update_values.extend([datetime.utcnow().isoformat(), article_id])

        query = f"UPDATE articles SET {', '.join(update_fields)} WHERE article_id = ?"
        cursor.execute(query, update_values)

        # 处理标签更新
        if article_update.tag is not None:
            # 删除旧的标签关联
            cursor.execute("DELETE FROM article_tags WHERE article_id = ?", (article_id,))

            # 如果有新标签，添加新的标签关联
            if article_update.tag:
                # 查找或创建标签
                cursor.execute("SELECT tag_id FROM tags WHERE tag_name = ?", (article_update.tag,))
                tag_row = cursor.fetchone()

                if tag_row:
                    tag_id = tag_row["tag_id"]
                else:
                    cursor.execute("""
                        INSERT INTO tags (tag_name, created_at)
                        VALUES (?, ?)
                    """, (article_update.tag, datetime.utcnow().isoformat()))
                    tag_id = cursor.lastrowid

                # 添加文章标签关联
                cursor.execute("""
                    INSERT INTO article_tags (article_id, tag_id)
                    VALUES (?, ?)
                """, (article_id, tag_id))

        conn.commit()

        # 返回更新后的文章
        cursor.execute("""
            SELECT a.*, u.userName as author
            FROM articles a
            JOIN users u ON a.user_id = u.user_id
            WHERE a.article_id = ?
        """, (article_id,))

        updated_article = cursor.fetchone()
        return ArticleResponse(**dict(updated_article))

    finally:
        conn.close()

@app.delete("/articles/{article_id}")
async def delete_article(
    article_id: int,
    current_user: dict = Depends(get_current_user)
):
    """删除文章"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        # 检查文章是否存在
        cursor.execute("SELECT user_id FROM articles WHERE article_id = ?", (article_id,))
        article = cursor.fetchone()
        if not article:
            raise HTTPException(status_code=404, detail="文章不存在")

        check_permission(current_user, article["user_id"])

        cursor.execute("DELETE FROM articles WHERE article_id = ?", (article_id,))
        conn.commit()

        return {"message": "文章删除成功"}

    finally:
        conn.close()

# ========== 标签管理接口 ==========

@app.get("/tags", response_model=List[TagResponse])
async def get_tags():
    """获取所有标签"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT t.*, COUNT(at.article_id) as article_count
            FROM tags t
            LEFT JOIN article_tags at ON t.tag_id = at.tag_id
            GROUP BY t.tag_id, t.tag_name, t.description, t.created_at
            ORDER BY article_count DESC
        """)

        tags = [TagResponse(**dict(row)) for row in cursor.fetchall()]
        return tags

    finally:
        conn.close()

@app.get("/public/tags", response_model=List[TagResponse])
async def get_public_tags():
    """获取公开标签列表"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT t.*, COUNT(at.article_id) as article_count
            FROM tags t
            LEFT JOIN article_tags at ON t.tag_id = at.tag_id
            WHERE at.article_id IN (SELECT article_id FROM articles WHERE status = 'published')
            GROUP BY t.tag_id, t.tag_name, t.description, t.created_at
            ORDER BY article_count DESC
        """)

        tags = [TagResponse(**dict(row)) for row in cursor.fetchall()]
        return tags

    finally:
        conn.close()

@app.post("/tags", response_model=TagResponse)
async def create_tag(
    tag_name: str = Form(...),
    description: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user)
):
    """创建标签"""
    check_permission(current_user)

    conn = get_db()
    cursor = conn.cursor()

    try:
        # 检查标签是否已存在
        cursor.execute("SELECT tag_id FROM tags WHERE tag_name = ?", (tag_name,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="标签已存在")

        # 创建标签
        cursor.execute("""
            INSERT INTO tags (tag_name, description, created_at)
            VALUES (?, ?, ?)
        """, (tag_name, description, datetime.utcnow().isoformat()))

        tag_id = cursor.lastrowid
        conn.commit()

        # 返回创建的标签
        cursor.execute("SELECT * FROM tags WHERE tag_id = ?", (tag_id,))
        new_tag = cursor.fetchone()

        # 添加 article_count 字段
        tag_dict = dict(new_tag)
        tag_dict["article_count"] = 0

        return TagResponse(**tag_dict)

    finally:
        conn.close()

# ========== 管理员接口 ==========

@app.get("/admin/users", response_model=List[UserResponse])
async def get_users(current_user: dict = Depends(get_current_user)):
    """获取所有用户（管理员）"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")

    conn = get_db()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
        users = [UserResponse(**dict(row)) for row in cursor.fetchall()]
        return users

    finally:
        conn.close()

@app.put("/admin/users/{user_id}/status")
async def update_user_status(
    user_id: int,
    status: str = Form(..., regex="^(active|inactive)$"),
    current_user: dict = Depends(get_current_user)
):
    """更新用户状态（管理员）"""
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="需要管理员权限")

    conn = get_db()
    cursor = conn.cursor()

    try:
        # 检查用户是否存在
        cursor.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="用户不存在")

        # 更新用户状态
        cursor.execute("""
            UPDATE users SET status = ?, updated_at = ? WHERE user_id = ?
        """, (status, datetime.utcnow().isoformat(), user_id))
        conn.commit()

        return {"message": "用户状态更新成功"}

    finally:
        conn.close()

# ========== 搜索接口 ==========

@app.get("/articles/search")
async def search_articles(
    q: str = Query(..., min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """搜索文章"""
    conn = get_db()
    cursor = conn.cursor()

    try:
        # 构建搜索条件
        search_conditions = []
        search_params = []

        # 根据用户角色设置权限条件
        if current_user["role"] == "reader":
            search_conditions.append("a.status = 'published'")
        elif current_user["role"] == "blogger":
            search_conditions.append("(a.status = 'published' OR a.user_id = ?)")
            search_params.append(current_user["user_id"])
        # 管理员可以搜索所有文章

        # 添加搜索条件
        search_conditions.append("(a.articleName LIKE ? OR a.content LIKE ?)")
        search_params.extend([f"%{q}%", f"%{q}%"])

        where_clause = " AND ".join(search_conditions)

        query = f"""
            SELECT a.*, u.userName as author
            FROM articles a
            JOIN users u ON a.user_id = u.user_id
            WHERE {where_clause}
            ORDER BY a.updated_at DESC
            LIMIT ? OFFSET ?
        """
        search_params.extend([limit, skip])

        cursor.execute(query, search_params)
        articles = [ArticleResponse(**dict(row)) for row in cursor.fetchall()]

        return articles

    finally:
        conn.close()
