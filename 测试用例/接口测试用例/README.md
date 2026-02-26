# 个人博客系统接口测试用例

本文档包含个人博客系统后端API的完整测试用例和测试工具。

## 📁 文件说明

- `API测试用例.md` - 详细的手动测试用例文档
- `Postman集合.json` - Postman API测试集合
- `自动化测试示例.py` - Python自动化测试脚本示例
- `测试数据生成器.py` - 测试数据生成工具

## 🚀 快速开始

### 1. 环境准备

确保后端服务正在运行：

```bash
cd ../后端文件夹
python start.py
```

### 2. 生成测试数据

```bash
python 测试数据生成器.py
```

### 3. 运行自动化测试

```bash
# 安装测试依赖
pip install pytest requests

# 运行测试
pytest 自动化测试示例.py -v
```

## 🧪 测试方法

### 方法一：手动测试（推荐新手）

1. **使用API测试用例.md**
   - 按照文档中的测试步骤手动执行
   - 记录测试结果和发现的问题

2. **使用Postman**
   - 导入 `Postman集合.json`
   - 设置环境变量：`base_url = http://localhost:8000`
   - 按顺序执行请求

### 方法二：自动化测试

1. **安装依赖**
   ```bash
   pip install pytest requests
   ```

2. **运行测试**
   ```bash
   pytest 自动化测试示例.py -v -s
   ```

3. **生成测试报告**
   ```bash
   pytest 自动化测试示例.py --html=report.html
   ```

### 方法三：使用现有测试脚本

后端文件夹中的 `test_api.py` 提供了基础的API测试：

```bash
cd ../后端文件夹
python test_api.py
```

## 📊 测试覆盖范围

### 功能模块
- ✅ 健康检查
- ✅ 用户注册/登录
- ✅ 用户信息管理
- ✅ 头像上传/删除
- ✅ 文章CRUD操作
- ✅ 文章搜索
- ✅ 标签管理
- ✅ 管理员功能

### 测试类型
- ✅ 功能测试
- ✅ 边界测试
- ✅ 错误处理测试
- ✅ 权限测试
- ✅ 数据验证测试

## 🔧 环境变量

测试脚本使用的环境变量：

```bash
# API基础URL
BASE_URL=http://localhost:8000

# 认证令牌（运行时自动获取）
ACCESS_TOKEN=your_jwt_token_here
```

## 📝 测试数据

### 默认测试账户

| 用户名 | 密码 | 角色 | 权限 |
|--------|------|------|------|
| admin | admin123 | admin | 所有权限 |
| testblogger | password123 | blogger | 发布文章 |
| testuser1 | password123 | reader | 只读 |

### 测试文章

系统会自动生成多篇测试文章，涵盖不同状态：
- 已发布文章（published）
- 草稿文章（draft）
- 归档文章（archived）

## 🐛 常见问题

### Q: 测试失败，提示"服务器未运行"
A: 确保后端服务已启动：
```bash
cd ../后端文件夹
python start.py
```

### Q: 数据库连接失败
A: 重新初始化数据库：
```bash
cd ../数据库初始化
python init_database_sqlite.py
```

### Q: 权限错误
A: 检查用户角色和认证令牌是否正确

### Q: 文件上传测试失败
A: 确保uploads目录存在且有写权限

## 📈 测试报告

### 执行测试后的检查项

1. **功能完整性**
   - [ ] 所有API端点响应正常
   - [ ] 权限控制正确
   - [ ] 数据验证有效

2. **性能表现**
   - [ ] 响应时间 < 500ms
   - [ ] 支持并发请求
   - [ ] 内存使用正常

3. **安全性**
   - [ ] JWT令牌验证
   - [ ] SQL注入防护
   - [ ] XSS防护

4. **错误处理**
   - [ ] 适当的HTTP状态码
   - [ ] 有意义的错误信息
   - [ ] 日志记录完整

## 🔄 持续集成

建议将这些测试集成到CI/CD流程中：

```yaml
# .github/workflows/api-tests.yml
name: API Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.8'
      - name: Install dependencies
        run: |
          cd 后端文件夹
          pip install -r requirements.txt
          pip install pytest requests
      - name: Run API tests
        run: |
          cd 测试用例/接口测试用例
          pytest 自动化测试示例.py
```

## 📞 支持

如果遇到测试问题，请：

1. 检查错误日志
2. 验证环境配置
3. 查看API文档：`http://localhost:8000/docs`
4. 提交Issue报告

---

## 📚 相关文档

- [API文档](../后端文件夹/README.md)
- [数据库设计](../../数据库初始化/README.md)
- [部署指南](../README.md)