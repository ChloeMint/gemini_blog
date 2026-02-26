#!/usr/bin/env python3
"""
个人博客系统 API 测试脚本
"""

import requests
import json
import os
import sys

# 导入配置
from config import HOST, PORT

# 配置
# 如果 HOST 是 0.0.0.0（绑定所有接口），测试时使用 localhost
TEST_HOST = "localhost" if HOST == "0.0.0.0" else HOST
BASE_URL = f"http://{TEST_HOST}:{PORT}"
TEST_IMAGE_PATH = None  # 如果有测试图片，可以设置路径

def print_separator(title):
    """打印分隔符"""
    print(f"\n{'='*20} {title} {'='*20}")

def test_health():
    """测试健康检查"""
    print_separator("健康检查")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ 健康检查通过")
            print(f"响应: {response.json()}")
            return True
        else:
            print(f"❌ 健康检查失败: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        return False

def test_user_registration():
    """测试用户注册"""
    print_separator("用户注册")

    import time
    timestamp = str(int(time.time()))

    user_data = {
        "userName": f"testuser{timestamp}",
        "email": f"test{timestamp}@example.com",
        "password": "password123"
    }

    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
        if response.status_code == 200:
            print("✅ 用户注册成功")
            user = response.json()
            print(f"用户ID: {user['user_id']}")
            print(f"用户名: {user['userName']}")
            return user
        else:
            print(f"❌ 用户注册失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def test_user_login():
    """测试用户登录"""
    print_separator("用户登录")

    login_data = {
        "userName": "testuser",
        "password": "password123"
    }

    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            token_data = response.json()
            print("✅ 用户登录成功")
            print(f"令牌类型: {token_data['token_type']}")
            return token_data['access_token']
        else:
            print(f"❌ 用户登录失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def test_get_user_info(token):
    """测试获取用户信息"""
    print_separator("获取用户信息")

    headers = {"Authorization": f"Bearer {token}"}

    try:
        response = requests.get(f"{BASE_URL}/users/me", headers=headers)
        if response.status_code == 200:
            user = response.json()
            print("✅ 获取用户信息成功")
            print(f"用户ID: {user['user_id']}")
            print(f"用户名: {user['userName']}")
            print(f"邮箱: {user['email']}")
            print(f"角色: {user['role']}")
            return user
        else:
            print(f"❌ 获取用户信息失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def test_create_article(token):
    """测试创建文章"""
    print_separator("创建文章")

    article_data = {
        "articleName": "测试文章",
        "content": "这是测试文章的内容。包含了一些示例文本。",
        "tag": "测试,示例"
    }

    headers = {"Authorization": f"Bearer {token}"}

    try:
        response = requests.post(f"{BASE_URL}/articles", json=article_data, headers=headers)
        if response.status_code == 200:
            article = response.json()
            print("✅ 文章创建成功")
            print(f"文章ID: {article['article_id']}")
            print(f"标题: {article['articleName']}")
            print(f"状态: {article['status']}")
            return article
        else:
            print(f"❌ 文章创建失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def test_get_articles(token):
    """测试获取文章列表"""
    print_separator("获取文章列表")

    headers = {"Authorization": f"Bearer {token}"}

    try:
        response = requests.get(f"{BASE_URL}/articles", headers=headers)
        if response.status_code == 200:
            articles = response.json()
            print("✅ 获取文章列表成功")
            print(f"文章数量: {len(articles)}")
            if articles:
                article = articles[0]
                print(f"第一篇文章: {article['articleName']} (ID: {article['article_id']})")
            return articles
        else:
            print(f"❌ 获取文章列表失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def test_publish_article(token, article_id):
    """测试发布文章"""
    print_separator("发布文章")

    update_data = {
        "status": "published"
    }

    headers = {"Authorization": f"Bearer {token}"}

    try:
        response = requests.put(f"{BASE_URL}/articles/{article_id}", json=update_data, headers=headers)
        if response.status_code == 200:
            article = response.json()
            print("✅ 文章发布成功")
            print(f"文章状态: {article['status']}")
            print(f"发布时间: {article['published_at']}")
            return article
        else:
            print(f"❌ 文章发布失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def test_get_tags():
    """测试获取标签"""
    print_separator("获取标签")

    try:
        response = requests.get(f"{BASE_URL}/tags")
        if response.status_code == 200:
            tags = response.json()
            print("✅ 获取标签成功")
            print(f"标签数量: {len(tags)}")
            if tags:
                tag = tags[0]
                print(f"热门标签: {tag['tag_name']} (文章数: {tag['article_count']})")
            return tags
        else:
            print(f"❌ 获取标签失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def test_search_articles(token):
    """测试搜索文章"""
    print_separator("搜索文章")

    headers = {"Authorization": f"Bearer {token}"}
    params = {"q": "测试"}

    try:
        response = requests.get(f"{BASE_URL}/articles/search", params=params, headers=headers)
        if response.status_code == 200:
            result = response.json()
            print("✅ 文章搜索成功")
            print(f"搜索结果数量: {result['total']}")
            return result
        else:
            print(f"❌ 文章搜索失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def test_upload_avatar(token):
    """测试上传头像"""
    print_separator("上传头像")

    if not TEST_IMAGE_PATH or not os.path.exists(TEST_IMAGE_PATH):
        print("⚠️  跳过头像上传测试（未找到测试图片）")
        print(f"测试图片路径: {TEST_IMAGE_PATH}")
        return None

    headers = {"Authorization": f"Bearer {token}"}

    try:
        with open(TEST_IMAGE_PATH, "rb") as f:
            files = {"file": ("test_avatar.jpg", f, "image/jpeg")}
            response = requests.post(f"{BASE_URL}/users/me/avatar", files=files, headers=headers)

        if response.status_code == 200:
            result = response.json()
            print("✅ 头像上传成功")
            print(f"头像URL: {result['avatar_url']}")
            return result
        else:
            print(f"❌ 头像上传失败: {response.status_code}")
            print(f"错误信息: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        return None

def main():
    """主测试函数"""
    print("🧪 个人博客系统 API 测试")
    print("=" * 50)

    # 检查服务器是否运行
    if not test_health():
        print("\n❌ 服务器未运行或连接失败")
        print("请先启动服务器: python main.py")
        sys.exit(1)

    # 用户注册
    user = test_user_registration()
    if not user:
        print("\n❌ 用户注册失败，停止测试")
        sys.exit(1)

    # 用户登录
    token = test_user_login()
    if not token:
        print("\n❌ 用户登录失败，停止测试")
        sys.exit(1)

    # 获取用户信息
    user_info = test_get_user_info(token)
    if not user_info:
        print("\n⚠️  获取用户信息失败，但继续测试")

    # 创建文章
    article = test_create_article(token)
    if not article:
        print("\n⚠️  文章创建失败，但继续测试")
        article_id = None
    else:
        article_id = article['article_id']

    # 获取文章列表
    articles = test_get_articles(token)

    # 发布文章
    if article_id:
        published_article = test_publish_article(token, article_id)

    # 获取标签
    tags = test_get_tags()

    # 搜索文章
    search_result = test_search_articles(token)

    # 上传头像（如果有测试图片）
    avatar_result = test_upload_avatar(token)

    # 测试完成
    print_separator("测试完成")
    print("✅ API 测试完成")
    print("\n📖 访问完整 API 文档: http://localhost:8000/docs")
    print("🔧 如需更多测试，可以使用 API 文档中的交互界面")

if __name__ == "__main__":
    main()