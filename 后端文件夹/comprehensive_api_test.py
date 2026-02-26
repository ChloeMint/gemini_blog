#!/usr/bin/env python3
"""
个人博客系统完整API测试脚本
测试所有接口功能
"""

import requests
import json
import time
import os

# 配置
BASE_URL = "http://localhost:8000"
TEST_USER = {
    "userName": f"testuser{int(time.time())}",
    "email": f"test{int(time.time())}@example.com",
    "password": "password123"
}

def print_separator(title):
    """打印分隔符"""
    print(f"\n{'='*60} {title} {'='*60}")

def print_result(success, message, data=None):
    """打印测试结果"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status}: {message}")
    if data and not success:
        print(f"  错误详情: {data}")

def test_health():
    """测试健康检查"""
    print_separator("健康检查")
    try:
        response = requests.get(f"{BASE_URL}/health")
        success = response.status_code == 200
        print_result(success, f"健康检查 - 状态码: {response.status_code}")
        if success:
            print(f"  响应: {response.json()}")
        return success
    except Exception as e:
        print_result(False, f"健康检查连接失败: {e}")
        return False

def test_user_registration():
    """测试用户注册"""
    print_separator("用户注册")
    try:
        response = requests.post(f"{BASE_URL}/register", json=TEST_USER)
        success = response.status_code == 200
        print_result(success, f"用户注册 - 状态码: {response.status_code}")
        if success:
            user_data = response.json()
            print(f"  用户ID: {user_data.get('user_id')}")
            print(f"  用户名: {user_data.get('userName')}")
            return user_data
        else:
            print(f"  错误: {response.text}")
            return None
    except Exception as e:
        print_result(False, f"用户注册失败: {e}")
        return None

def test_user_login():
    """测试用户登录"""
    print_separator("用户登录")
    try:
        login_data = {
            "userName": TEST_USER["userName"],
            "password": TEST_USER["password"]
        }
        response = requests.post(f"{BASE_URL}/login", json=login_data)
        success = response.status_code == 200
        print_result(success, f"用户登录 - 状态码: {response.status_code}")
        if success:
            auth_data = response.json()
            token = auth_data.get("access_token")
            user = auth_data.get("user")
            print(f"  Token: {token[:20]}...")
            print(f"  用户: {user.get('userName')}")
            return token, user
        else:
            print(f"  错误: {response.text}")
            return None, None
    except Exception as e:
        print_result(False, f"用户登录失败: {e}")
        return None, None

def test_get_user_info(token):
    """测试获取用户信息"""
    print_separator("获取用户信息")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/users/me", headers=headers)
        success = response.status_code == 200
        print_result(success, f"获取用户信息 - 状态码: {response.status_code}")
        if success:
            user_data = response.json()
            print(f"  用户名: {user_data.get('userName')}")
            print(f"  邮箱: {user_data.get('email')}")
            return user_data
        else:
            print(f"  错误: {response.text}")
            return None
    except Exception as e:
        print_result(False, f"获取用户信息失败: {e}")
        return None

def test_get_public_articles():
    """测试获取公开文章列表"""
    print_separator("获取公开文章列表")
    try:
        response = requests.get(f"{BASE_URL}/public/articles")
        success = response.status_code == 200
        print_result(success, f"获取公开文章列表 - 状态码: {response.status_code}")
        if success:
            articles = response.json()
            print(f"  文章数量: {len(articles)}")
            if articles:
                print(f"  第一篇文章: {articles[0].get('articleName')}")
                return articles[0].get('article_id')
            return None
        else:
            print(f"  错误: {response.text}")
            return None
    except Exception as e:
        print_result(False, f"获取公开文章列表失败: {e}")
        return None

def test_get_articles(token):
    """测试获取认证文章列表"""
    print_separator("获取认证文章列表")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/articles", headers=headers)
        success = response.status_code == 200
        print_result(success, f"获取认证文章列表 - 状态码: {response.status_code}")
        if success:
            articles = response.json()
            print(f"  文章数量: {len(articles)}")
            return len(articles) > 0
        else:
            print(f"  错误: {response.text}")
            return False
    except Exception as e:
        print_result(False, f"获取认证文章列表失败: {e}")
        return False

def test_get_public_article(article_id):
    """测试获取公开单篇文章"""
    if not article_id:
        print_separator("获取公开单篇文章 - 跳过（无文章ID）")
        return False

    print_separator("获取公开单篇文章")
    try:
        response = requests.get(f"{BASE_URL}/public/articles/{article_id}")
        success = response.status_code == 200
        print_result(success, f"获取公开单篇文章 - 状态码: {response.status_code}")
        if success:
            article = response.json()
            print(f"  文章标题: {article.get('articleName')}")
            print(f"  作者: {article.get('author')}")
            return True
        else:
            print(f"  错误: {response.text}")
            return False
    except Exception as e:
        print_result(False, f"获取公开单篇文章失败: {e}")
        return False

def test_get_article(token, article_id):
    """测试获取认证单篇文章"""
    if not article_id:
        print_separator("获取认证单篇文章 - 跳过（无文章ID）")
        return False

    print_separator("获取认证单篇文章")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/articles/{article_id}", headers=headers)
        success = response.status_code == 200
        print_result(success, f"获取认证单篇文章 - 状态码: {response.status_code}")
        if success:
            article = response.json()
            print(f"  文章标题: {article.get('articleName')}")
            return True
        else:
            print(f"  错误: {response.text}")
            return False
    except Exception as e:
        print_result(False, f"获取认证单篇文章失败: {e}")
        return False

def test_create_article(token):
    """测试创建文章"""
    print_separator("创建文章")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        article_data = {
            "articleName": "测试文章",
            "content": "这是测试文章的内容",
            "tag": "测试",
            "status": "published"
        }
        response = requests.post(f"{BASE_URL}/articles", json=article_data, headers=headers)
        success = response.status_code == 200
        print_result(success, f"创建文章 - 状态码: {response.status_code}")
        if success:
            article = response.json()
            print(f"  文章ID: {article.get('article_id')}")
            print(f"  文章标题: {article.get('articleName')}")
            return article.get('article_id')
        else:
            print(f"  错误: {response.text}")
            return None
    except Exception as e:
        print_result(False, f"创建文章失败: {e}")
        return None

def test_update_article(token, article_id):
    """测试更新文章"""
    if not article_id:
        print_separator("更新文章 - 跳过（无文章ID）")
        return False

    print_separator("更新文章")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        update_data = {
            "articleName": "更新后的测试文章",
            "content": "这是更新后的测试文章内容"
        }
        response = requests.put(f"{BASE_URL}/articles/{article_id}", json=update_data, headers=headers)
        success = response.status_code == 200
        print_result(success, f"更新文章 - 状态码: {response.status_code}")
        if success:
            article = response.json()
            print(f"  更新后的标题: {article.get('articleName')}")
            return True
        else:
            print(f"  错误: {response.text}")
            return False
    except Exception as e:
        print_result(False, f"更新文章失败: {e}")
        return False

def test_delete_article(token, article_id):
    """测试删除文章"""
    if not article_id:
        print_separator("删除文章 - 跳过（无文章ID）")
        return False

    print_separator("删除文章")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.delete(f"{BASE_URL}/articles/{article_id}", headers=headers)
        success = response.status_code == 200
        print_result(success, f"删除文章 - 状态码: {response.status_code}")
        if success:
            print("  文章删除成功")
            return True
        else:
            print(f"  错误: {response.text}")
            return False
    except Exception as e:
        print_result(False, f"删除文章失败: {e}")
        return False

def test_get_public_tags():
    """测试获取公开标签"""
    print_separator("获取公开标签")
    try:
        response = requests.get(f"{BASE_URL}/public/tags")
        success = response.status_code == 200
        print_result(success, f"获取公开标签 - 状态码: {response.status_code}")
        if success:
            tags = response.json()
            print(f"  标签数量: {len(tags)}")
            return True
        else:
            print(f"  错误: {response.text}")
            return False
    except Exception as e:
        print_result(False, f"获取公开标签失败: {e}")
        return False

def test_get_tags(token):
    """测试获取认证标签"""
    print_separator("获取认证标签")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/tags", headers=headers)
        success = response.status_code == 200
        print_result(success, f"获取认证标签 - 状态码: {response.status_code}")
        if success:
            tags = response.json()
            print(f"  标签数量: {len(tags)}")
            return True
        else:
            print(f"  错误: {response.text}")
            return False
    except Exception as e:
        print_result(False, f"获取认证标签失败: {e}")
        return False

def test_search_articles(token):
    """测试搜索文章"""
    print_separator("搜索文章")
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/articles/search?q=测试", headers=headers)
        success = response.status_code == 200
        print_result(success, f"搜索文章 - 状态码: {response.status_code}")
        if success:
            articles = response.json()
            print(f"  搜索结果数量: {len(articles)}")
            return True
        else:
            print(f"  错误: {response.text}")
            return False
    except Exception as e:
        print_result(False, f"搜索文章失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始个人博客系统API完整测试")
    print("=" * 120)

    # 测试结果统计
    results = []

    # 1. 健康检查
    results.append(("健康检查", test_health()))

    # 2. 用户注册
    user_data = test_user_registration()
    results.append(("用户注册", user_data is not None))

    if user_data:
        # 3. 用户登录
        token, user = test_user_login()
        results.append(("用户登录", token is not None))

        if token:
            # 4. 获取用户信息
            results.append(("获取用户信息", test_get_user_info(token) is not None))

            # 5. 获取公开文章列表
            first_article_id = test_get_public_articles()
            results.append(("获取公开文章列表", first_article_id is not None))

            # 6. 获取认证文章列表
            results.append(("获取认证文章列表", test_get_articles(token)))

            # 7. 获取公开单篇文章
            results.append(("获取公开单篇文章", test_get_public_article(first_article_id)))

            # 8. 获取认证单篇文章
            results.append(("获取认证单篇文章", test_get_article(token, first_article_id)))

            # 9. 创建文章
            created_article_id = test_create_article(token)
            results.append(("创建文章", created_article_id is not None))

            # 10. 更新文章
            if created_article_id:
                results.append(("更新文章", test_update_article(token, created_article_id)))

            # 11. 删除文章
            if created_article_id:
                results.append(("删除文章", test_delete_article(token, created_article_id)))

            # 12. 获取公开标签
            results.append(("获取公开标签", test_get_public_tags()))

            # 13. 获取认证标签
            results.append(("获取认证标签", test_get_tags(token)))

            # 14. 搜索文章
            results.append(("搜索文章", test_search_articles(token)))

    # 打印测试总结
    print_separator("测试总结")
    total_tests = len(results)
    passed_tests = sum(1 for _, result in results if result)
    failed_tests = total_tests - passed_tests

    print(f"总测试数: {total_tests}")
    print(f"通过: {passed_tests}")
    print(f"失败: {failed_tests}")
    print(".1f"
    print("\n详细结果:")
    for test_name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {test_name}")

    if failed_tests == 0:
        print("\n🎉 所有API接口测试通过！")
    else:
        print(f"\n⚠️  有 {failed_tests} 个接口测试失败，请检查相关功能。")

if __name__ == "__main__":
    main()