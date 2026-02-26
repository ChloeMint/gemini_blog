-- 个人博客系统数据库初始化脚本
-- 创建数据库
CREATE DATABASE IF NOT EXISTS personal_blog_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE personal_blog_db;

-- ========== 1. 用户管理模块 ==========

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
    username VARCHAR(50) UNIQUE NOT NULL COMMENT '用户名',
    email VARCHAR(100) UNIQUE NOT NULL COMMENT '邮箱',
    password_hash VARCHAR(255) NOT NULL COMMENT 'bcrypt加密密码',
    nickname VARCHAR(100) COMMENT '昵称',
    avatar_url VARCHAR(255) COMMENT '头像URL',
    bio TEXT COMMENT '个人简介',
    role ENUM('admin', 'blogger', 'reader') DEFAULT 'reader' COMMENT '角色：管理员、博主、读者',
    status ENUM('active', 'inactive', 'banned') DEFAULT 'active' COMMENT '用户状态',
    last_login_time TIMESTAMP NULL COMMENT '最后登录时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ========== 2. 内容管理模块 ==========

-- 文章表
CREATE TABLE IF NOT EXISTS articles (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '文章ID',
    user_id INT NOT NULL COMMENT '作者ID',
    title VARCHAR(255) NOT NULL COMMENT '文章标题',
    slug VARCHAR(255) UNIQUE COMMENT '文章URL slug',
    content LONGTEXT NOT NULL COMMENT '文章内容',
    excerpt VARCHAR(500) COMMENT '文章摘要',
    cover_image_url VARCHAR(255) COMMENT '封面图片URL',
    status ENUM('draft', 'published', 'archived') DEFAULT 'draft' COMMENT '文章状态',
    view_count INT DEFAULT 0 COMMENT '浏览次数',
    like_count INT DEFAULT 0 COMMENT '点赞数',
    comment_count INT DEFAULT 0 COMMENT '评论数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    published_at TIMESTAMP NULL COMMENT '发布时间',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_published_at (published_at),
    INDEX idx_slug (slug),
    FULLTEXT INDEX ft_content (title, content, excerpt)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文章表';

-- 页面表
CREATE TABLE IF NOT EXISTS pages (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '页面ID',
    user_id INT NOT NULL COMMENT '创建者ID',
    title VARCHAR(255) NOT NULL COMMENT '页面标题',
    slug VARCHAR(255) UNIQUE COMMENT '页面URL slug',
    content LONGTEXT NOT NULL COMMENT '页面内容',
    status ENUM('draft', 'published') DEFAULT 'draft' COMMENT '页面状态',
    view_count INT DEFAULT 0 COMMENT '浏览次数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_slug (slug)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='页面表';

-- ========== 3. 评论与互动模块 ==========

-- 评论表（支持嵌套）
CREATE TABLE IF NOT EXISTS comments (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '评论ID',
    article_id INT NOT NULL COMMENT '文章ID',
    user_id INT NOT NULL COMMENT '评论者ID',
    parent_id INT COMMENT '父评论ID（用于嵌套评论）',
    content TEXT NOT NULL COMMENT '评论内容',
    status ENUM('pending', 'approved', 'rejected', 'spam') DEFAULT 'pending' COMMENT '审核状态',
    like_count INT DEFAULT 0 COMMENT '点赞数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (article_id) REFERENCES articles(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (parent_id) REFERENCES comments(id) ON DELETE CASCADE,
    INDEX idx_article_id (article_id),
    INDEX idx_user_id (user_id),
    INDEX idx_parent_id (parent_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='评论表';

-- 点赞表
CREATE TABLE IF NOT EXISTS likes (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '点赞ID',
    user_id INT NOT NULL COMMENT '用户ID',
    target_type ENUM('article', 'comment') COMMENT '点赞目标类型',
    target_id INT NOT NULL COMMENT '点赞目标ID（文章或评论ID）',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE INDEX unique_like (user_id, target_type, target_id),
    INDEX idx_user_id (user_id),
    INDEX idx_target (target_type, target_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='点赞表';

-- 举报表
CREATE TABLE IF NOT EXISTS reports (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '举报ID',
    user_id INT NOT NULL COMMENT '举报者ID',
    target_type ENUM('article', 'comment', 'user') COMMENT '举报目标类型',
    target_id INT NOT NULL COMMENT '举报目标ID',
    reason VARCHAR(255) NOT NULL COMMENT '举报原因',
    description TEXT COMMENT '举报描述',
    status ENUM('pending', 'reviewing', 'resolved', 'dismissed') DEFAULT 'pending' COMMENT '处理状态',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    resolved_at TIMESTAMP NULL COMMENT '处理时间',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_target (target_type, target_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='举报表';

-- 消息通知表
CREATE TABLE IF NOT EXISTS notifications (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '通知ID',
    user_id INT NOT NULL COMMENT '接收者ID',
    actor_id INT COMMENT '触发者ID',
    type ENUM('comment_reply', 'article_comment', 'comment_like', 'system') DEFAULT 'system' COMMENT '通知类型',
    content VARCHAR(255) NOT NULL COMMENT '通知内容',
    related_type ENUM('article', 'comment') COMMENT '关联对象类型',
    related_id INT COMMENT '关联对象ID',
    is_read BOOLEAN DEFAULT FALSE COMMENT '是否已读',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (actor_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_is_read (is_read),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='通知表';

-- ========== 4. 搜索与标签模块 ==========

-- 标签表
CREATE TABLE IF NOT EXISTS tags (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '标签ID',
    name VARCHAR(50) UNIQUE NOT NULL COMMENT '标签名称',
    slug VARCHAR(50) UNIQUE COMMENT '标签URL slug',
    description VARCHAR(255) COMMENT '标签描述',
    article_count INT DEFAULT 0 COMMENT '文章数量',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FULLTEXT INDEX ft_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='标签表';

-- 文章-标签关联表
CREATE TABLE IF NOT EXISTS article_tags (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '关联ID',
    article_id INT NOT NULL COMMENT '文章ID',
    tag_id INT NOT NULL COMMENT '标签ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (article_id) REFERENCES articles(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
    UNIQUE INDEX unique_article_tag (article_id, tag_id),
    INDEX idx_article_id (article_id),
    INDEX idx_tag_id (tag_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='文章-标签关联表';

-- 搜索历史表（用于推荐和分析）
CREATE TABLE IF NOT EXISTS search_history (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '搜索ID',
    user_id INT COMMENT '用户ID（可为空表示匿名）',
    keyword VARCHAR(255) NOT NULL COMMENT '搜索关键词',
    result_count INT DEFAULT 0 COMMENT '搜索结果数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_keyword (keyword),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='搜索历史表';

-- ========== 5. 推荐系统 ==========

-- 相关文章推荐表
CREATE TABLE IF NOT EXISTS article_recommendations (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '推荐记录ID',
    article_id INT NOT NULL COMMENT '原文章ID',
    recommended_article_id INT NOT NULL COMMENT '推荐文章ID',
    score DECIMAL(5, 2) DEFAULT 0 COMMENT '相关性分数',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (article_id) REFERENCES articles(id) ON DELETE CASCADE,
    FOREIGN KEY (recommended_article_id) REFERENCES articles(id) ON DELETE CASCADE,
    UNIQUE INDEX unique_recommendation (article_id, recommended_article_id),
    INDEX idx_score (score)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='相关文章推荐表';

-- ========== 初始化视图和存储过程 ==========

-- 创建热门文章视图
CREATE OR REPLACE VIEW hot_articles AS
SELECT 
    a.id,
    a.title,
    a.user_id,
    u.nickname,
    a.view_count,
    a.like_count,
    a.comment_count,
    (a.view_count * 0.3 + a.like_count * 0.5 + a.comment_count * 0.2) AS score,
    a.published_at
FROM articles a
JOIN users u ON a.user_id = u.id
WHERE a.status = 'published'
ORDER BY score DESC;

-- 创建标签的流行度视图
CREATE OR REPLACE VIEW popular_tags AS
SELECT 
    t.id,
    t.name,
    t.slug,
    COUNT(at.article_id) AS article_count
FROM tags t
LEFT JOIN article_tags at ON t.id = at.tag_id
GROUP BY t.id, t.name, t.slug
ORDER BY article_count DESC;

-- ========== 数据库注释 ==========
/*
数据库设计说明：

1. 用户管理模块：
   - users 表用于存储用户信息，支持 JWT 无状态认证
   - 密码使用 bcrypt 加密，存储在 password_hash 字段

2. 内容管理模块：
   - articles 表支持文章的增删改查
   - pages 表支持自定义页面
   - 都使用全文索引支持搜索

3. 评论与互动模块：
   - comments 表支持嵌套评论（parent_id 字段）
   - likes 表记录文章和评论的点赞
   - reports 表记录举报信息
   - notifications 表记录各种交互通知

4. 搜索与标签模块：
   - tags 表存储标签
   - article_tags 表建立文章与标签的多对多关系
   - search_history 表记录搜索历史
   - 支持全文搜索

5. 推荐系统：
   - article_recommendations 表存储相关文章推荐
   - 包含相关性分数

性能优化设计：
- 所有主键使用 AUTO_INCREMENT
- 使用了大量索引加快查询速度
- 关键字段使用 UNIQUE 约束防止重复
- 使用了全文索引支持模糊搜索
- 外键约束维护数据一致性
- UTF8MB4 编码支持完整的 Unicode 字符集
*/
