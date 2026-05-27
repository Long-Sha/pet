# 宠物医院管理系统

> 基于 Spring Boot 3 + Vue 3 的前后端分离宠物医院管理系统

## 项目简介

宠物医院管理系统是一个功能完整的宠物医院管理平台，包含宠物预约、医生管理、疫苗管理、养宠知识等功能，并集成了 AI 宠物识别和智能对话能力。

## 功能特性

- 🏥 **宠物医院管理**: 轮播图、医生管理、疫苗管理、预约管理、养宠知识
- 👨‍⚕️ **智能预约**: 在线预约医生和疫苗，实时状态跟踪
- 🤖 **AI 集成**: 集成阿里云通义千问大模型，提供智能问答
- 📱 **响应式设计**: 适配桌面和移动端
- 🔐 **权限管理**: 基于角色的权限控制系统
- 📊 **数据可视化**: 图表展示关键业务数据
- 🔧 **代码生成**: 自动生成 CRUD 代码，提高开发效率

## 技术栈

### 后端
- Spring Boot 3.5.0
- Java 17
- MyBatis + PageHelper
- MySQL 8.0
- Spring Security + JWT
- Druid 连接池
- LangChain4j (AI 集成)

### 前端
- Vue 3 + Composition API
- Element Plus UI
- Vite 构建工具
- Axios HTTP 客户端
- Pinia 状态管理
- Vue Router 4

### 开发工具
- Maven 3.6+
- Node.js 18+
- Git

## 快速开始

### 1. 环境准备

确保安装以下软件：
- JDK 17+
- MySQL 8.0+
- Node.js 18+
- Maven 3.6+

### 2. 数据库初始化

```sql
-- 创建数据库
CREATE DATABASE `pet-hospital` CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;

-- 导入数据（在项目根目录执行）
mysql -u root -p pet-hospital < huacai-springboot3/sql/pet-hospital.sql
```

### 3. 后端启动

```bash
# 进入后端目录
cd huacai-springboot3

# 修改数据库配置（如果需要）
# 编辑 src/main/resources/application-druid.yml

# 运行后端
mvn spring-boot:run
```

后端默认运行在：http://localhost:8080

### 4. 前端启动

```bash
# 进入前端目录
cd huacai-admin-vue3

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端默认运行在：http://localhost:90

### 5. 访问系统

1. 打开浏览器访问：http://localhost:90
2. 使用默认账号登录：
   - 用户名：`admin`
   - 密码：`admin123`

> **提示**: 如果无法登录，可能是密码加密问题。请参考 [DEPLOYMENT.md](DEPLOYMENT.md) 中的密码重置说明。

## 项目结构

```
pet-hospital-web/
├── huacai-springboot3/         # Spring Boot 后端
│   ├── src/main/java/com/huacai/
│   ├── src/main/resources/     # 配置文件
│   │   ├── application.yml     # 主配置
│   │   └── application-druid.yml # 数据库配置
│   └── sql/                    # 数据库脚本
└── huacai-admin-vue3/          # Vue 3 前端
    ├── src/                    # 前端源码
    ├── vite.config.js          # Vite 配置
    └── package.json
```

## 配置说明

### 重要配置项

1. **数据库配置** (`huacai-springboot3/src/main/resources/application-druid.yml`)
   - `url`: 数据库连接地址
   - `username`: 数据库用户名
   - `password`: 数据库密码

2. **文件上传路径** (`huacai-springboot3/src/main/resources/application.yml`)
   - `huacai.profile`: 文件保存目录

3. **AI 服务配置** (`huacai-springboot3/src/main/resources/application.yml`)
   - `langchain4j.community.dashscope.chat-model.api-key`: 阿里云 API Key

### 默认账号

| 用户名 | 密码 | 角色 | 说明 |
|--------|------|------|------|
| admin | admin123 | 超级管理员 | 系统管理员，拥有所有权限 |
| 张三 | 123456 | 普通用户 | 示例用户 |

## 开发指南

### 后端开发

```bash
# 导入项目到 IDE（推荐 IntelliJ IDEA）
# 运行 HuacaiApplication.java 启动类

# 代码生成功能
# 访问：http://localhost:8080/tool/gen
# 选择表生成对应的 Controller、Service、Mapper、Vue 页面
```

### 前端开发

```bash
# 安装依赖
npm install

# 开发模式（热重载）
npm run dev

# 构建生产版本
npm run build:prod

# 预览生产版本
npm run preview
```

## 部署指南

详细部署步骤请参考 [DEPLOYMENT.md](DEPLOYMENT.md)，包括：

1. 生产环境部署
2. Nginx 配置
3. Docker 部署（可选）
4. 系统监控和维护

## 接口文档

- Swagger UI: http://localhost:8080/swagger-ui/index.html
- OpenAPI 文档: http://localhost:8080/v3/api-docs

## 监控管理

- Druid 监控: http://localhost:8080/druid
  - 用户名: `huacai`
  - 密码: `123456`
- 健康检查: http://localhost:8080/actuator/health

## 常见问题

### 1. 端口占用
- 后端端口：在 `application.yml` 中修改 `server.port`
- 前端端口：在 `vite.config.js` 中修改 `server.port`

### 2. 数据库连接失败
- 检查 MySQL 服务是否启动
- 验证数据库用户名密码
- 检查防火墙设置

### 3. 前端代理配置
开发环境下，前端通过代理访问后端 API，配置在 `vite.config.js` 的 `proxy` 部分。

### 4. 文件上传失败
- 检查 `huacai.profile` 配置的目录是否存在
- 确保应用有目录的读写权限

## 更新日志

### v1.0.0 (2025-10-30)
- 初始版本发布
- 实现基础宠物医院管理功能
- 集成 AI 智能对话
- 完成前后端分离架构

## 许可证

MIT License

## 联系方式

- 项目作者: 花菜
- 邮箱: huacai@qq.com

---

**提示**：首次部署请务必修改默认密码和敏感配置项！