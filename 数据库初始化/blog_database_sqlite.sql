-- 个人博客系统 SQLite 数据库初始化脚本
-- 直接在 SQLite 中执行此脚本

-- 创建用户表
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    userName TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    avatar TEXT,
    role TEXT DEFAULT 'blogger' CHECK (role IN ('admin', 'blogger', 'reader')),
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'banned')),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(userName, email)
);

-- 创建文章表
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
);

-- 创建标签表
CREATE TABLE IF NOT EXISTS tags (
    tag_id INTEGER PRIMARY KEY AUTOINCREMENT,
    tag_name TEXT UNIQUE NOT NULL,
    description TEXT,
    article_count INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 创建文章-标签关联表
CREATE TABLE IF NOT EXISTS article_tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (article_id) REFERENCES articles(article_id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id) REFERENCES tags(tag_id) ON DELETE CASCADE,
    UNIQUE(article_id, tag_id)
);

-- 创建相关文章推荐表
CREATE TABLE IF NOT EXISTS article_recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article_id INTEGER NOT NULL,
    recommended_article_id INTEGER NOT NULL,
    score REAL DEFAULT 0.0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (article_id) REFERENCES articles(article_id) ON DELETE CASCADE,
    FOREIGN KEY (recommended_article_id) REFERENCES articles(article_id) ON DELETE CASCADE,
    UNIQUE(article_id, recommended_article_id)
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_users_userName ON users(userName);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_users_status ON users(status);

CREATE INDEX IF NOT EXISTS idx_articles_user_id ON articles(user_id);
CREATE INDEX IF NOT EXISTS idx_articles_status ON articles(status);
CREATE INDEX IF NOT EXISTS idx_articles_published_at ON articles(published_at);

CREATE INDEX IF NOT EXISTS idx_tags_tag_name ON tags(tag_name);

CREATE INDEX IF NOT EXISTS idx_article_tags_article_id ON article_tags(article_id);
CREATE INDEX IF NOT EXISTS idx_article_tags_tag_id ON article_tags(tag_id);

CREATE INDEX IF NOT EXISTS idx_recommendations_score ON article_recommendations(score);

-- 插入默认管理员用户（密码：admin123，使用 bcrypt 加密）
INSERT OR IGNORE INTO users (userName, email, password, avatar, role, status) VALUES
('admin', 'admin@blog.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPjYQmLxEJnOy', NULL, 'admin', 'active');

-- 插入默认标签
INSERT OR IGNORE INTO tags (tag_name, description) VALUES
('技术', '技术相关文章'),
('生活', '生活随笔'),
('教程', '教程指南'),
('分享', '经验分享');

-- 创建视图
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
ORDER BY score DESC;

CREATE VIEW IF NOT EXISTS tag_stats AS
SELECT
    t.tag_id,
    t.tag_name,
    t.description,
    COUNT(at.article_id) AS article_count
FROM tags t
LEFT JOIN article_tags at ON t.tag_id = at.tag_id
GROUP BY t.tag_id, t.tag_name, t.description
ORDER BY article_count DESC;

-- 创建触发器自动更新时间戳
CREATE TRIGGER IF NOT EXISTS update_users_timestamp
    AFTER UPDATE ON users
    FOR EACH ROW
    WHEN NEW.updated_at = OLD.updated_at
BEGIN
    UPDATE users SET updated_at = CURRENT_TIMESTAMP WHERE user_id = NEW.user_id;
END;

CREATE TRIGGER IF NOT EXISTS update_articles_timestamp
    AFTER UPDATE ON articles
    FOR EACH ROW
    WHEN NEW.updated_at = OLD.updated_at
BEGIN
    UPDATE articles SET updated_at = CURRENT_TIMESTAMP WHERE article_id = NEW.article_id;
END;