import sqlite3

# 连接数据库
conn = sqlite3.connect('blog_database.db')
cursor = conn.cursor()

# 检查文章数量
cursor.execute('SELECT COUNT(*) FROM articles')
article_count = cursor.fetchone()[0]
print(f'文章数量: {article_count}')

# 检查文章详情
cursor.execute('SELECT article_id, articleName, status, user_id, tag, created_at FROM articles LIMIT 10')
articles = cursor.fetchall()
print('文章列表:')
for art in articles:
    print(f'ID: {art[0]}, 标题: {art[1]}, 状态: {art[2]}, 用户ID: {art[3]}, 标签: {art[4]}, 创建时间: {art[5]}')

# 检查标签数量
cursor.execute('SELECT COUNT(*) FROM tags')
tag_count = cursor.fetchone()[0]
print(f'标签数量: {tag_count}')

# 检查标签详情
cursor.execute('SELECT tag_id, tag_name, article_count FROM tags')
tags = cursor.fetchall()
print('标签列表:')
for tag in tags:
    print(f'ID: {tag[0]}, 名称: {tag[1]}, 文章数量: {tag[2]}')

# 检查文章-标签关联
cursor.execute('SELECT COUNT(*) FROM article_tags')
at_count = cursor.fetchone()[0]
print(f'文章-标签关联数量: {at_count}')

cursor.execute('SELECT at.id, at.article_id, at.tag_id, a.articleName, t.tag_name FROM article_tags at JOIN articles a ON at.article_id = a.article_id JOIN tags t ON at.tag_id = t.tag_id LIMIT 10')
associations = cursor.fetchall()
print('文章-标签关联:')
for assoc in associations:
    print(f'关联ID: {assoc[0]}, 文章ID: {assoc[1]}, 标签ID: {assoc[2]}, 文章: {assoc[3]}, 标签: {assoc[4]}')

# 检查用户
cursor.execute('SELECT user_id, userName, role FROM users')
users = cursor.fetchall()
print('用户列表:')
for user in users:
    print(f'ID: {user[0]}, 用户名: {user[1]}, 角色: {user[2]}')

conn.close()