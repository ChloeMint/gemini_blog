import sqlite3

# 连接数据库
conn = sqlite3.connect('blog_database.db')
cursor = conn.cursor()

print("开始修复标签文章数量统计...")

try:
    # 更新所有标签的article_count
    cursor.execute("""
        UPDATE tags
        SET article_count = (
            SELECT COUNT(at.article_id)
            FROM article_tags at
            WHERE at.tag_id = tags.tag_id
        )
    """)

    conn.commit()
    print("标签文章数量已更新")

    # 验证更新结果
    cursor.execute("SELECT tag_id, tag_name, article_count FROM tags ORDER BY article_count DESC")
    tags = cursor.fetchall()
    print("更新后的标签统计:")
    for tag in tags:
        print(f"ID: {tag[0]}, 名称: {tag[1]}, 文章数量: {tag[2]}")

except Exception as e:
    print(f"更新失败: {e}")
    conn.rollback()
finally:
    conn.close()

print("修复完成！")