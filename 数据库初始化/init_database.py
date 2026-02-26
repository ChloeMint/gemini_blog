"""
个人博客系统数据库初始化脚本
支持通过 SQLAlchemy ORM 创建数据库和表
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Enum, ForeignKey, UniqueConstraint, Index, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
import enum

Base = declarative_base()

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

class PageStatus(enum.Enum):
    """页面状态枚举"""
    DRAFT = "draft"
    PUBLISHED = "published"

class CommentStatus(enum.Enum):
    """评论状态枚举"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    SPAM = "spam"

class TargetType(enum.Enum):
    """目标类型枚举"""
    ARTICLE = "article"
    COMMENT = "comment"
    USER = "user"

class NotificationType(enum.Enum):
    """通知类型枚举"""
    COMMENT_REPLY = "comment_reply"
    ARTICLE_COMMENT = "article_comment"
    COMMENT_LIKE = "comment_like"
    SYSTEM = "system"

class ReportStatus(enum.Enum):
    """举报状态枚举"""
    PENDING = "pending"
    REVIEWING = "reviewing"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"

# ========== 数据模型定义 ==========

class User(Base):
    """用户表"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="用户ID")
    username = Column(String(50), unique=True, nullable=False, comment="用户名")
    email = Column(String(100), unique=True, nullable=False, comment="邮箱")
    password_hash = Column(String(255), nullable=False, comment="bcrypt加密密码")
    nickname = Column(String(100), comment="昵称")
    avatar_url = Column(String(255), comment="头像URL")
    bio = Column(Text, comment="个人简介")
    role = Column(Enum(UserRole), default=UserRole.READER, comment="角色：管理员、博主、读者")
    status = Column(Enum(UserStatus), default=UserStatus.ACTIVE, comment="用户状态")
    last_login_time = Column(DateTime, comment="最后登录时间")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    
    # 关系
    articles = relationship("Article", back_populates="author", cascade="all, delete-orphan")
    pages = relationship("Page", back_populates="author", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="author", cascade="all, delete-orphan")
    likes = relationship("Like", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="reporter", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="recipient", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_username", "username"),
        Index("idx_email", "email"),
        Index("idx_role", "role"),
        Index("idx_created_at", "created_at"),
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, role={self.role})>"


class Article(Base):
    """文章表"""
    __tablename__ = "articles"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="文章ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="作者ID")
    title = Column(String(255), nullable=False, comment="文章标题")
    slug = Column(String(255), unique=True, comment="文章URL slug")
    content = Column(Text, nullable=False, comment="文章内容")
    excerpt = Column(String(500), comment="文章摘要")
    cover_image_url = Column(String(255), comment="封面图片URL")
    status = Column(Enum(ArticleStatus), default=ArticleStatus.DRAFT, comment="文章状态")
    view_count = Column(Integer, default=0, comment="浏览次数")
    like_count = Column(Integer, default=0, comment="点赞数")
    comment_count = Column(Integer, default=0, comment="评论数")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    published_at = Column(DateTime, nullable=True, comment="发布时间")
    
    # 关系
    author = relationship("User", back_populates="articles")
    comments = relationship("Comment", back_populates="article", cascade="all, delete-orphan")
    tags = relationship("Tag", secondary="article_tags", back_populates="articles")
    
    __table_args__ = (
        Index("idx_user_id", "user_id"),
        Index("idx_status", "status"),
        Index("idx_published_at", "published_at"),
        Index("idx_slug", "slug"),
    )
    
    def __repr__(self):
        return f"<Article(id={self.id}, title={self.title}, status={self.status})>"


class Page(Base):
    """页面表"""
    __tablename__ = "pages"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="页面ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="创建者ID")
    title = Column(String(255), nullable=False, comment="页面标题")
    slug = Column(String(255), unique=True, comment="页面URL slug")
    content = Column(Text, nullable=False, comment="页面内容")
    status = Column(Enum(PageStatus), default=PageStatus.DRAFT, comment="页面状态")
    view_count = Column(Integer, default=0, comment="浏览次数")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    
    # 关系
    author = relationship("User", back_populates="pages")
    
    __table_args__ = (
        Index("idx_user_id", "user_id"),
        Index("idx_status", "status"),
        Index("idx_slug", "slug"),
    )
    
    def __repr__(self):
        return f"<Page(id={self.id}, title={self.title})>"


class Comment(Base):
    """评论表（支持嵌套）"""
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="评论ID")
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, comment="文章ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="评论者ID")
    parent_id = Column(Integer, ForeignKey("comments.id", ondelete="CASCADE"), comment="父评论ID（用于嵌套评论）")
    content = Column(Text, nullable=False, comment="评论内容")
    status = Column(Enum(CommentStatus), default=CommentStatus.PENDING, comment="审核状态")
    like_count = Column(Integer, default=0, comment="点赞数")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")
    
    # 关系
    article = relationship("Article", back_populates="comments")
    author = relationship("User", back_populates="comments")
    replies = relationship("Comment", remote_side=[id], cascade="all, delete-orphan")
    
    __table_args__ = (
        Index("idx_article_id", "article_id"),
        Index("idx_user_id", "user_id"),
        Index("idx_parent_id", "parent_id"),
        Index("idx_status", "status"),
        Index("idx_created_at", "created_at"),
    )
    
    def __repr__(self):
        return f"<Comment(id={self.id}, article_id={self.article_id}, status={self.status})>"


class Like(Base):
    """点赞表"""
    __tablename__ = "likes"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="点赞ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="用户ID")
    target_type = Column(Enum(TargetType), comment="点赞目标类型")
    target_id = Column(Integer, nullable=False, comment="点赞目标ID（文章或评论ID）")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    
    # 关系
    user = relationship("User", back_populates="likes")
    
    __table_args__ = (
        UniqueConstraint("user_id", "target_type", "target_id", name="unique_like"),
        Index("idx_user_id", "user_id"),
        Index("idx_target", "target_type", "target_id"),
    )
    
    def __repr__(self):
        return f"<Like(id={self.id}, user_id={self.user_id}, target={self.target_type}:{self.target_id})>"


class Report(Base):
    """举报表"""
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="举报ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="举报者ID")
    target_type = Column(Enum(TargetType), comment="举报目标类型")
    target_id = Column(Integer, nullable=False, comment="举报目标ID")
    reason = Column(String(255), nullable=False, comment="举报原因")
    description = Column(Text, comment="举报描述")
    status = Column(Enum(ReportStatus), default=ReportStatus.PENDING, comment="处理状态")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    resolved_at = Column(DateTime, nullable=True, comment="处理时间")
    
    # 关系
    reporter = relationship("User", back_populates="reports")
    
    __table_args__ = (
        Index("idx_user_id", "user_id"),
        Index("idx_target", "target_type", "target_id"),
        Index("idx_status", "status"),
        Index("idx_created_at", "created_at"),
    )
    
    def __repr__(self):
        return f"<Report(id={self.id}, target={self.target_type}:{self.target_id}, status={self.status})>"


class Notification(Base):
    """消息通知表"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="通知ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="接收者ID")
    actor_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), comment="触发者ID")
    type = Column(Enum(NotificationType), default=NotificationType.SYSTEM, comment="通知类型")
    content = Column(String(255), nullable=False, comment="通知内容")
    related_type = Column(Enum(TargetType), comment="关联对象类型")
    related_id = Column(Integer, comment="关联对象ID")
    is_read = Column(Boolean, default=False, comment="是否已读")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    
    # 关系
    recipient = relationship("User", back_populates="notifications", foreign_keys=[user_id])
    
    __table_args__ = (
        Index("idx_user_id", "user_id"),
        Index("idx_is_read", "is_read"),
        Index("idx_created_at", "created_at"),
    )
    
    def __repr__(self):
        return f"<Notification(id={self.id}, user_id={self.user_id}, type={self.type})>"


class Tag(Base):
    """标签表"""
    __tablename__ = "tags"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="标签ID")
    name = Column(String(50), unique=True, nullable=False, comment="标签名称")
    slug = Column(String(50), unique=True, comment="标签URL slug")
    description = Column(String(255), comment="标签描述")
    article_count = Column(Integer, default=0, comment="文章数量")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    
    # 关系
    articles = relationship("Article", secondary="article_tags", back_populates="tags")
    
    def __repr__(self):
        return f"<Tag(id={self.id}, name={self.name})>"


class ArticleTag(Base):
    """文章-标签关联表"""
    __tablename__ = "article_tags"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="关联ID")
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, comment="文章ID")
    tag_id = Column(Integer, ForeignKey("tags.id", ondelete="CASCADE"), nullable=False, comment="标签ID")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    
    __table_args__ = (
        UniqueConstraint("article_id", "tag_id", name="unique_article_tag"),
        Index("idx_article_id", "article_id"),
        Index("idx_tag_id", "tag_id"),
    )
    
    def __repr__(self):
        return f"<ArticleTag(article_id={self.article_id}, tag_id={self.tag_id})>"


class SearchHistory(Base):
    """搜索历史表"""
    __tablename__ = "search_history"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="搜索ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), comment="用户ID（可为空表示匿名）")
    keyword = Column(String(255), nullable=False, comment="搜索关键词")
    result_count = Column(Integer, default=0, comment="搜索结果数")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    
    __table_args__ = (
        Index("idx_keyword", "keyword"),
        Index("idx_created_at", "created_at"),
    )
    
    def __repr__(self):
        return f"<SearchHistory(keyword={self.keyword}, result_count={self.result_count})>"


class ArticleRecommendation(Base):
    """相关文章推荐表"""
    __tablename__ = "article_recommendations"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="推荐记录ID")
    article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, comment="原文章ID")
    recommended_article_id = Column(Integer, ForeignKey("articles.id", ondelete="CASCADE"), nullable=False, comment="推荐文章ID")
    score = Column(String(5), default="0.00", comment="相关性分数")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    
    __table_args__ = (
        UniqueConstraint("article_id", "recommended_article_id", name="unique_recommendation"),
        Index("idx_score", "score"),
    )
    
    def __repr__(self):
        return f"<ArticleRecommendation(article_id={self.article_id}, recommended={self.recommended_article_id}, score={self.score})>"


# ========== 数据库初始化函数 ==========

def init_database(database_url="mysql+pymysql://root:password@localhost:3306/personal_blog_db"):
    """
    初始化数据库
    
    Args:
        database_url: 数据库连接字符串
    
    Example:
        init_database("mysql+pymysql://root:password@localhost:3306/personal_blog_db")
    """
    engine = create_engine(database_url, echo=True)
    Base.metadata.create_all(engine)
    print("✓ 数据库初始化完成！")
    return engine


def drop_all_tables(database_url="mysql+pymysql://root:password@localhost:3306/personal_blog_db"):
    """
    删除所有表（谨慎使用）
    
    Args:
        database_url: 数据库连接字符串
    """
    engine = create_engine(database_url, echo=True)
    Base.metadata.drop_all(engine)
    print("✓ 所有表已删除！")


def get_session(database_url="mysql+pymysql://root:password@localhost:3306/personal_blog_db"):
    """
    获取数据库会话
    
    Args:
        database_url: 数据库连接字符串
    
    Returns:
        Session: SQLAlchemy 会话对象
    """
    engine = create_engine(database_url)
    Session = sessionmaker(bind=engine)
    return Session()


if __name__ == "__main__":
    # 初始化数据库
    # 注意：需要修改 MySQL 连接信息
    database_url = "mysql+pymysql://root:password@localhost:3306/personal_blog_db"
    init_database(database_url)
