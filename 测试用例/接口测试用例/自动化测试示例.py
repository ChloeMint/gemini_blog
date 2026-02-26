#!/usr/bin/env python3
"""
个人博客系统 API 自动化测试脚本示例
使用 pytest 和 requests 进行接口测试
"""

import pytest
import requests
import json
import time
from typing import Dict, Any


class TestBlogAPI:
    """博客系统API测试类"""

    BASE_URL = "http://localhost:8000"

    def setup_method(self):
        """测试前准备"""
        self.session = requests.Session()
        self.tokens = {}
        self.test_data = {}

    def teardown_method(self):
        """测试后清理"""
        self.session.close()

    def test_health_check(self):
        """测试健康检查接口"""
        response = self.session.get(f"{self.BASE_URL}/health")
        assert response.status_code == 200

        data = response.json()
        assert "status" in data
        assert "database" in data
        assert data["status"] == "healthy"
        assert data["database"] == "connected"

    def test_user_registration(self):
        """测试用户注册"""
        # 生成唯一的用户名
        timestamp = str(int(time.time()))
        user_data = {
            "userName": f"testuser{timestamp}",
            "email": f"test{timestamp}@example.com",
            "password": "password123"
        }

        response = self.session.post(
            f"{self.BASE_URL}/auth/register",
            json=user_data
        )
        assert response.status_code == 201

        data = response.json()
        assert "message" in data
        assert "user_id" in data
        assert data["message"] == "用户注册成功"

        # 保存用户ID用于后续测试
        self.test_data["user_id"] = data["user_id"]
        self.test_data["user_data"] = user_data

    def test_user_login(self):
        """测试用户登录"""
        assert "user_data" in self.test_data, "需要先运行用户注册测试"

        login_data = {
            "userName": self.test_data["user_data"]["userName"],
            "password": self.test_data["user_data"]["password"]
        }

        response = self.session.post(
            f"{self.BASE_URL}/auth/login",
            json=login_data
        )
        assert response.status_code == 200

        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"

        # 保存token用于后续测试
        self.tokens["user"] = data["access_token"]
        self.session.headers.update({
            "Authorization": f"Bearer {data['access_token']}"
        })

    def test_get_current_user(self):
        """测试获取当前用户信息"""
        assert "user" in self.tokens, "需要先运行用户登录测试"

        response = self.session.get(f"{self.BASE_URL}/users/me")
        assert response.status_code == 200

        data = response.json()
        assert "user_id" in data
        assert "userName" in data
        assert "email" in data
        assert "role" in data
        assert data["role"] == "reader"

    def test_create_article(self):
        """测试创建文章"""
        assert "user" in self.tokens, "需要先运行用户登录测试"

        article_data = {
            "articleName": "测试文章标题",
            "content": "这是测试文章的内容",
            "tag": "技术"
        }

        response = self.session.post(
            f"{self.BASE_URL}/articles",
            json=article_data
        )
        assert response.status_code == 201

        data = response.json()
        assert "message" in data
        assert "article_id" in data
        assert data["message"] == "文章创建成功"

        # 保存文章ID
        self.test_data["article_id"] = data["article_id"]

    def test_get_articles(self):
        """测试获取文章列表"""
        assert "user" in self.tokens, "需要先运行用户登录测试"

        response = self.session.get(f"{self.BASE_URL}/articles")
        assert response.status_code == 200

        data = response.json()
        assert "articles" in data
        assert "total" in data
        assert "page" in data
        assert "size" in data
        assert isinstance(data["articles"], list)

    def test_update_article(self):
        """测试更新文章"""
        assert "user" in self.tokens, "需要先运行用户登录测试"
        assert "article_id" in self.test_data, "需要先运行创建文章测试"

        update_data = {
            "articleName": "更新后的标题",
            "content": "更新后的内容",
            "status": "published"
        }

        response = self.session.put(
            f"{self.BASE_URL}/articles/{self.test_data['article_id']}",
            json=update_data
        )
        assert response.status_code == 200

        data = response.json()
        assert "message" in data
        assert data["message"] == "文章更新成功"

    def test_get_single_article(self):
        """测试获取单篇文章"""
        assert "user" in self.tokens, "需要先运行用户登录测试"
        assert "article_id" in self.test_data, "需要先运行创建文章测试"

        response = self.session.get(
            f"{self.BASE_URL}/articles/{self.test_data['article_id']}"
        )
        assert response.status_code == 200

        data = response.json()
        assert "article_id" in data
        assert "articleName" in data
        assert "content" in data
        assert data["article_id"] == self.test_data["article_id"]

    def test_search_articles(self):
        """测试搜索文章"""
        assert "user" in self.tokens, "需要先运行用户登录测试"

        response = self.session.get(
            f"{self.BASE_URL}/articles/search",
            params={"q": "测试", "page": 1, "size": 10}
        )
        assert response.status_code == 200

        data = response.json()
        assert "articles" in data
        assert "total" in data
        assert isinstance(data["articles"], list)

    def test_get_tags(self):
        """测试获取标签列表"""
        response = self.session.get(f"{self.BASE_URL}/tags")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            tag = data[0]
            assert "tag_id" in tag
            assert "tag_name" in tag
            assert "article_count" in tag

    def test_delete_article(self):
        """测试删除文章"""
        assert "user" in self.tokens, "需要先运行用户登录测试"
        assert "article_id" in self.test_data, "需要先运行创建文章测试"

        response = self.session.delete(
            f"{self.BASE_URL}/articles/{self.test_data['article_id']}"
        )
        assert response.status_code == 200

        data = response.json()
        assert "message" in data
        assert data["message"] == "文章删除成功"

    def test_admin_login(self):
        """测试管理员登录"""
        login_data = {
            "userName": "admin",
            "password": "admin123"
        }

        response = self.session.post(
            f"{self.BASE_URL}/auth/login",
            json=login_data
        )
        assert response.status_code == 200

        data = response.json()
        assert "access_token" in data

        # 保存管理员token
        self.tokens["admin"] = data["access_token"]

    def test_admin_get_users(self):
        """测试管理员获取用户列表"""
        assert "admin" in self.tokens, "需要先运行管理员登录测试"

        # 临时设置管理员token
        original_auth = self.session.headers.get("Authorization")
        self.session.headers.update({
            "Authorization": f"Bearer {self.tokens['admin']}"
        })

        try:
            response = self.session.get(f"{self.BASE_URL}/admin/users")
            assert response.status_code == 200

            data = response.json()
            assert "users" in data
            assert "total" in data
            assert isinstance(data["users"], list)
        finally:
            # 恢复原来的认证
            if original_auth:
                self.session.headers.update({"Authorization": original_auth})
            else:
                self.session.headers.pop("Authorization", None)

    def test_unauthorized_access(self):
        """测试未授权访问"""
        # 清除认证头
        self.session.headers.pop("Authorization", None)

        response = self.session.get(f"{self.BASE_URL}/users/me")
        assert response.status_code == 401

        data = response.json()
        assert "detail" in data

    def test_invalid_registration(self):
        """测试无效注册"""
        invalid_data = {
            "userName": "",  # 空用户名
            "email": "invalid-email",  # 无效邮箱
            "password": "123"  # 密码太短
        }

        response = self.session.post(
            f"{self.BASE_URL}/auth/register",
            json=invalid_data
        )
        assert response.status_code == 422  # 验证错误

    def test_not_found_article(self):
        """测试访问不存在的文章"""
        assert "user" in self.tokens, "需要先运行用户登录测试"

        response = self.session.get(f"{self.BASE_URL}/articles/99999")
        assert response.status_code == 404

        data = response.json()
        assert "detail" in data


# 运行测试的辅助函数
def run_tests():
    """运行所有测试"""
    print("🧪 开始运行个人博客系统API测试...")
    print("=" * 50)

    # 这里可以添加更复杂的测试运行逻辑
    # 例如：设置测试环境、生成测试报告等

    print("✅ 测试脚本加载完成")
    print("💡 运行命令: pytest test_api_automated.py -v")


if __name__ == "__main__":
    run_tests()