# 个人博客系统前端

基于 Vue 3 + Element Plus 的个人博客系统前端应用。

## 功能特性

- ✅ 用户认证（注册、登录、登出）
- ✅ 文章管理（创建、编辑、删除、查看）
- ✅ 用户个人中心（信息管理、头像上传）
- ✅ 文章搜索和标签筛选
- ✅ 响应式设计
- ✅ 管理员用户管理
- ✅ JWT认证
- ✅ RESTful API集成

## 技术栈

- **Vue 3** - 渐进式JavaScript框架
- **Vue Router 4** - 官方路由管理器
- **Element Plus** - Vue 3 UI组件库
- **Axios** - HTTP客户端
- **Vite** - 快速构建工具

## 项目结构

```
src/
├── api/                 # API接口
│   ├── auth.js         # 认证相关API
│   ├── article.js      # 文章相关API
│   ├── tag.js          # 标签和管理员API
│   └── config.js       # Axios配置
├── components/         # 全局组件
│   └── BlogHeader.vue  # 导航栏组件
├── composables/        # 组合式函数
│   └── useAuth.js      # 认证状态管理
├── router/             # 路由配置
│   ├── index.js        # 路由定义
│   └── guard.js        # 路由守卫
├── views/              # 页面组件
│   ├── Home.vue        # 首页
│   ├── Login.vue       # 登录页
│   ├── Register.vue    # 注册页
│   ├── ArticleList.vue # 文章列表
│   ├── ArticleDetail.vue # 文章详情
│   ├── ArticleCreate.vue # 创建文章
│   ├── ArticleEdit.vue   # 编辑文章
│   ├── Profile.vue       # 个人中心
│   └── AdminUsers.vue    # 管理员用户管理
├── App.vue             # 根组件
└── main.js             # 应用入口
```

## 快速开始

### 环境要求

- Node.js >= 16
- npm 或 yarn

### 安装依赖

```bash
cd 前端文件夹
npm install
```

### 开发环境运行

```bash
npm run dev
```

访问 http://localhost:3000

### 构建生产版本

```bash
npm run build
```

### 预览生产版本

```bash
npm run preview
```

## 环境配置

### 后端API地址

在 `vite.config.js` 中配置代理：

```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000', // 后端服务器地址
      changeOrigin: true,
      rewrite: (path) => path.replace(/^\/api/, '')
    }
  }
}
```

### 后端服务启动

确保后端服务正在运行：

```bash
cd ../后端文件夹
python start.py
```

## 主要功能说明

### 用户认证
- 用户注册和登录
- JWT token管理
- 路由访问控制

### 文章管理
- 文章的增删改查
- 草稿和发布状态管理
- 标签分类
- 文章搜索

### 用户中心
- 个人信息管理
- 头像上传
- 我的文章列表

### 管理员功能
- 用户状态管理（启用/禁用）
- 用户列表查看

## API接口

详见 `../测试用例/接口测试用例/API测试用例.md`

## 开发说明

### 代码规范

- 使用ES6+语法
- 遵循Vue 3 Composition API最佳实践
- 使用ESLint进行代码检查

### 组件开发

- 使用单文件组件(.vue)
- 遵循组件命名规范
- 合理使用组合式函数

### 状态管理

- 使用Vue 3的响应式系统
- 通过composables管理共享状态
- 认证状态全局管理

## 部署说明

### 构建静态文件

```bash
npm run build
```

生成的 `dist` 文件夹包含所有静态文件，可以部署到任何静态文件服务器。

### Nginx配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;
    root /path/to/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 常见问题

### 1. 后端连接失败
- 检查后端服务是否启动
- 确认API地址配置正确
- 查看浏览器控制台错误信息

### 2. 登录后跳转失败
- 检查JWT token是否正确存储
- 确认路由守卫配置正确

### 3. 样式显示异常
- 确认Element Plus正确引入
- 检查CSS样式冲突

## 贡献指南

1. Fork项目
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交Issue或Pull Request。