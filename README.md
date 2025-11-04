# 🚀 网站后端管理系统

**优化版本** - 完整的网站后端管理系统，支持多管理员账户、在线客服、博客发布、产品管理和访问统计功能。

## ✨ 优化特性

### 🔒 安全增强
- **密码加密**：使用 PBKDF2 算法，支持盐值加密
- **CSRF 防护**：全站 CSRF 令牌保护
- **输入验证**：严格的表单数据验证
- **会话安全**：安全的 Cookie 配置

### ⚡ 性能优化
- **数据库连接池**：SQLAlchemy 连接池管理
- **缓存策略**：智能数据缓存机制
- **异步处理**：支持异步任务处理
- **代码分割**：模块化架构设计

### 🛠️ 开发体验
- **类型注解**：完整的类型提示支持
- **错误处理**：统一的异常处理机制
- **日志系统**：结构化日志记录
- **配置管理**：环境变量配置支持

### 📊 监控分析
- **访问统计**：实时监控网站访问情况
- **性能指标**：响应时间、错误率监控
- **安全审计**：登录尝试、操作日志记录

## 功能特性

### 🔐 用户管理
- **多角色系统**：管理员、客服、普通用户
- **安全认证**：基于 Flask-Login 的会话管理
- **权限控制**：不同角色访问不同功能

### 📝 内容管理
- **博客系统**：发布、编辑、分类管理
- **产品管理**：产品上架、库存管理、图片上传
- **留言系统**：访客留言收集与回复

### 📊 统计分析
- **访问统计**：实时记录访问量、独立访客
- **IP分析**：地理位置分布、热门页面
- **数据可视化**：7天趋势、地域分布图表

### 💬 在线客服
- **实时聊天**：访客与客服在线沟通
- **会话管理**：聊天记录、会话转移
- **消息通知**：新消息提醒

## 技术栈

### 后端框架
- **Flask** - 轻量级 Web 框架
- **Flask-Login** - 用户会话管理
- **Flask-WTF** - 表单验证和 CSRF 保护
- **SQLAlchemy** - ORM 数据库操作

### 数据库
- **SQLite** - 开发环境数据库
- 支持 PostgreSQL/MySQL 生产环境部署

### 前端技术
- **Bootstrap 5** - 响应式 UI 框架
- **Font Awesome** - 图标库
- **jQuery** - JavaScript 库

## 快速开始

### 1. 环境准备

```bash
# 克隆项目
git clone <repository-url>
cd website-backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境

```bash
# 复制环境配置模板
cp .env.example .env

# 编辑 .env 文件，修改以下配置：
SECRET_KEY=your-secret-key-change-in-production
DATABASE_URL=sqlite:///site.db
```

### 3. 初始化数据库

```bash
# 运行初始化脚本
python run.py
```

脚本会自动：
- 创建数据库表结构
- 创建默认管理员账户 (admin/admin123)
- 创建客服账户 (service/service123)

### 4. 启动服务

```bash
# 开发模式启动
python run.py

# 或者直接运行
python app.py
```

服务启动后访问：
- 前端网站：http://localhost:5000
- 管理后台：http://localhost:5000/admin
- 登录页面：http://localhost:5000/login

## 默认账户

### 管理员账户
- **用户名**: admin
- **密码**: admin123
- **权限**: 完整系统管理权限

### 客服账户
- **用户名**: service
- **密码**: service123
- **权限**: 客服相关功能权限

## 功能模块

### 1. 仪表板 (/admin)
- 实时访问统计
- 7天趋势图表
- 热门页面排行
- 访客地域分布

### 2. 博客管理 (/admin/blogs)
- 博客列表查看
- 新建/编辑博客
- 分类和标签管理
- 发布状态控制

### 3. 产品管理 (/admin/products)
- 产品上架下架
- 库存管理
- 多图片上传
- 价格设置

### 4. 留言管理 (/admin/messages)
- 留言列表查看
- 状态标记（未读/已读/已回复）
- 在线回复功能
- IP地址追踪

### 5. 访问统计
- 实时访问记录
- IP地理位置分析
- 用户行为分析
- 数据导出功能

## 数据库结构

### 主要数据表

#### users 用户表
- id, username, email, password_hash
- role (admin/customer_service/user)
- is_active, created_at, last_login

#### blogs 博客表
- id, title, content, summary
- category, tags, cover_image
- is_published, view_count, author_id

#### products 产品表
- id, name, description, price
- category, images, stock
- is_available, view_count, creator_id

#### messages 留言表
- id, name, email, phone, subject
- content, ip_address, status
- replied_by, reply_content

#### visitors 访客表
- id, ip_address, user_agent
- country, region, city
- page_visited, visit_time

## API 接口

### 统计接口
```
GET /api/stats
返回：访问统计数据的 JSON 格式
```

### 聊天接口
```
POST /api/chat/send
参数：消息内容
返回：发送状态
```

## 部署指南

### 开发环境
```bash
python run.py
```

### 生产环境
1. 修改 .env 中的配置
2. 使用 Gunicorn 或 uWSGI 部署
3. 配置 Nginx 反向代理
4. 使用 PostgreSQL 数据库

### Docker 部署
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "run.py"]
```

## 安全配置

### 1. 密钥安全
- 生产环境使用强 SECRET_KEY
- 定期更换密钥
- 密钥文件权限控制

### 2. 数据库安全
- 使用环境变量存储数据库密码
- 定期备份数据库
- 限制数据库连接IP

### 3. 文件上传安全
- 限制上传文件类型和大小
- 文件重命名防止路径遍历
- 图片压缩和格式验证

## 故障排除

### 常见问题

1. **数据库连接失败**
   - 检查 DATABASE_URL 配置
   - 确认数据库服务运行

2. **图片上传失败**
   - 检查 uploads 目录权限
   - 确认文件大小限制

3. **登录失败**
   - 检查用户账户状态
   - 确认密码加密方式

### 日志查看
```bash
# 查看应用日志
tail -f logs/app.log

# 查看错误日志
tail -f logs/error.log
```

## 开发指南

### 添加新功能
1. 在 models.py 定义数据模型
2. 在 forms.py 创建表单类
3. 在 app.py 添加路由处理
4. 创建对应的模板文件

### 代码规范
- 遵循 PEP 8 编码规范
- 使用类型注解
- 编写单元测试
- 添加文档注释

## 许可证

本项目采用 MIT 许可证。

## 支持与贡献

如有问题或建议，请提交 Issue 或 Pull Request。

---

**注意**: 生产环境部署前请务必修改默认密码和密钥配置！