# 宠物医院管理系统部署文档

## 项目概述

宠物医院管理系统是一个基于 Spring Boot 3 + Vue 3 的前后端分离项目，包含宠物医院管理、预约、医生管理、疫苗管理、养宠知识等功能，并集成了 AI 宠物识别服务。

### 技术栈

- **后端**: Spring Boot 3.5.0, Java 17, MyBatis, MySQL 8.0
- **前端**: Vue 3, Element Plus, Vite
- **AI 服务**: 阿里云 DashScope (通义千问), Python FastAPI (宠物识别)
- **其他**: Druid 连接池, JWT 认证, Spring Security, LangChain4j

## 环境要求

### 硬件要求
- 内存: 4GB 以上
- 磁盘空间: 至少 10GB 可用空间

### 软件要求
1. **Java**: JDK 17 或更高版本
2. **Node.js**: 18.x 或更高版本 (包含 npm/yarn)
3. **MySQL**: 8.0 或更高版本
4. **Maven**: 3.6+ (用于后端构建)
5. **Python**: 3.8+ (可选，用于宠物识别服务)

## 部署步骤

### 1. 数据库部署

#### 1.1 安装 MySQL
- 下载并安装 MySQL 8.0+
- 设置 root 密码为 `123456` (或按需修改配置)

#### 1.2 创建数据库
```sql
CREATE DATABASE IF NOT EXISTS `pet-hospital` CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
```

#### 1.3 导入数据
使用提供的 SQL 文件初始化数据库：
```bash
mysql -u root -p pet-hospital < huacai-springboot3/sql/pet-hospital.sql
```

#### 1.4 修改数据库配置
如果使用不同的数据库连接信息，需要修改以下文件：
- `huacai-springboot3/src/main/resources/application-druid.yml`
  - `url`: 数据库连接地址
  - `username`: 数据库用户名
  - `password`: 数据库密码

### 2. 后端部署 (Spring Boot)

#### 2.1 环境准备
```bash
# 验证 Java 版本
java -version

# 验证 Maven
mvn -v
```

#### 2.2 配置修改
1. **应用配置** (`huacai-springboot3/src/main/resources/application.yml`):
   - 文件上传路径 `huacai.profile`: 根据需要修改
   - 服务器端口 `server.port`: 默认为 8080
   - AI 服务 API Key: 需要申请阿里云 DashScope API Key 并替换

2. **Druid 监控**:
   - 访问地址: `http://localhost:8080/druid`
   - 用户名: `huacai`
   - 密码: `123456`

#### 2.3 构建与运行

**方式一: 使用 Maven 直接运行**
```bash
cd huacai-springboot3
mvn spring-boot:run
```

**方式二: 打包后运行**
```bash
cd huacai-springboot3
mvn clean package -DskipTests
java -jar target/huacai-0.0.1-SNAPSHOT.jar
```

**方式三: 使用 Docker (可选)**
```dockerfile
# Dockerfile 示例
FROM openjdk:17-jdk-slim
COPY target/huacai-0.0.1-SNAPSHOT.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
```

#### 2.5 使用 IDE 开发 (可选)

对于开发人员，可以使用以下 IDE 导入和运行项目：

**IntelliJ IDEA**
1. 打开 IntelliJ IDEA
2. 选择 `File` → `Open`，选择 `huacai-springboot3` 目录
3. IDEA 会自动识别为 Maven 项目并下载依赖
4. 等待索引完成，找到主类 `HuacaiApplication.java`
5. 右键点击 `HuacaiApplication.java`，选择 `Run 'HuacaiApplication'`
6. 或使用工具栏的绿色运行按钮启动

**Eclipse**
1. 打开 Eclipse
2. 选择 `File` → `Import` → `Maven` → `Existing Maven Projects`
3. 选择 `huacai-springboot3` 目录
4. 等待项目导入和依赖下载
5. 右键点击项目 → `Run As` → `Spring Boot App`

**Visual Studio Code**
1. 打开 VS Code
2. 打开 `huacai-springboot3` 目录
3. 安装 Java 扩展包 (Extension Pack for Java)
4. VS Code 会自动识别为 Java 项目
5. 打开 `HuacaiApplication.java`，点击 `Run` 按钮启动

**前端开发 IDE**
- **VS Code**: 推荐使用，安装 Vue 官方扩展 (Volar)
- **WebStorm**: JetBrains 专业的 JavaScript/TypeScript IDE
- **HBuilder X**: 国产前端开发工具

#### 2.6 验证后端服务
访问以下接口验证服务是否正常：
- 健康检查: `http://localhost:8080/actuator/health`
- API 文档: `http://localhost:8080/swagger-ui/index.html`
- Druid 监控: `http://localhost:8080/druid`

### 3. 前端部署 (Vue 3)

#### 3.1 环境准备
```bash
# 验证 Node.js 版本
node -v

# 验证 npm/yarn
npm -v  # 或 yarn -v
```

#### 3.2 安装依赖
```bash
cd huacai-admin-vue3
npm install  # 或 yarn install
```

#### 3.3 配置修改
1. **开发环境配置** (`.env.development`):
   - `VITE_APP_BASE_API`: 后端 API 代理路径
   - 如果需要修改前端端口，修改 `vite.config.js` 中的 `server.port`

2. **生产环境配置** (`.env.production`):
   - 设置实际的后端 API 地址

#### 3.4 运行与构建

**开发模式运行**
```bash
npm run dev
```
访问: `http://localhost:90`

**构建生产版本**
```bash
npm run build:prod
```
构建产物位于 `dist/` 目录

**预览生产版本**
```bash
npm run preview
```

#### 3.5 Nginx 部署配置 (生产环境)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        root /path/to/huacai-admin-vue3/dist;
        index index.html;
        try_files $uri $uri/ /index.html;
    }
    
    location /api/ {
        proxy_pass http://localhost:8080/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 4. AI 服务配置 (可选)

#### 4.1 阿里云 DashScope
1. 注册阿里云账号并开通 DashScope 服务
2. 获取 API Key
3. 在 `application.yml` 中配置:
   ```yaml
   langchain4j:
     community:
       dashscope:
         chat-model:
           api-key: your-api-key-here
   ```

#### 4.2 宠物识别 Python 服务
项目配置了宠物识别服务接口，需要部署独立的 Python FastAPI 服务：
- 服务地址: `http://localhost:8000` (可在配置中修改)
- 需自行实现宠物识别逻辑

### 5. 系统初始化

#### 5.1 默认账号
- 管理员账号: `admin`
- 密码: `admin123` (建议首次登录后立即修改)

> **注意**: 如果使用提供的 SQL 文件初始化数据库，管理员密码已加密存储。若无法登录，可通过以下方式重置：
> 1. 修改数据库 `sys_user` 表中 `admin` 用户的密码字段为 `$2a$10$7JB720yubVSZvUI0rEqK/.VqGOZTH.ulu33dHOiBE8ByOhJIrdAu2` (对应明文密码 `admin123`)
> 2. 或使用代码生成的新用户功能创建新用户
> 
> 新用户初始密码可在 `sys_config` 表中配置，默认为 `123456`

#### 5.2 系统功能
1. **宠物医院管理**: 轮播图、医生管理、疫苗管理、预约管理、养宠知识
2. **系统管理**: 用户管理、角色管理、菜单管理、部门管理、字典管理
3. **代码生成**: 基于数据库表生成 CRUD 代码

## 配置文件详解

### 后端核心配置

#### `application.yml`
```yaml
server:
  port: 8080  # 服务端口

huacai:
  profile: D:/huacai/uploadPath  # 文件上传路径

token:
  secret: abcdefghijklmnopqrstuvwxyz  # JWT 密钥
  expireTime: 300  # token 有效期(分钟)

# AI 服务配置
langchain4j:
  community:
    dashscope:
      chat-model:
        model-name: qwen-max
        api-key: your-api-key
```

#### `application-druid.yml`
```yaml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/pet-hospital?useUnicode=true&characterEncoding=utf8
    username: root
    password: 123456
    druid:
      stat-view-servlet:
        login-username: huacai  # Druid 监控用户名
        login-password: 123456  # Druid 监控密码
```

### 前端配置

#### `vite.config.js`
```javascript
const baseUrl = 'http://localhost:8080'  // 后端地址
server: {
  port: 90,  # 前端开发服务器端口
  proxy: {
    '/dev-api': {
      target: baseUrl,  # API 代理
    }
  }
}
```

## 常见问题

### 1. 数据库连接失败
- 检查 MySQL 服务是否运行
- 验证数据库连接信息是否正确
- 检查防火墙设置

### 2. 端口冲突
- 修改 `application.yml` 中的 `server.port`
- 修改 `vite.config.js` 中的 `server.port`

### 3. 文件上传失败
- 检查 `huacai.profile` 配置的目录是否存在
- 确保应用有该目录的读写权限

### 4. AI 服务无法使用
- 检查阿里云 DashScope API Key 是否正确
- 确认网络可以访问阿里云服务

### 5. 前端无法访问后端
- 检查后端服务是否正常运行
- 确认跨域配置正确
- 检查代理配置

## 运维监控

### 健康检查
- Spring Boot Actuator: `http://localhost:8080/actuator/health`

### 性能监控
- Druid 监控: `http://localhost:8080/druid`
- 日志级别: 在 `application.yml` 中配置

### 日志查看
- 日志目录: `logs/` (相对应用运行目录)
- 日志级别配置:
  ```yaml
  logging:
    level:
      com.huacai: debug
      org.springframework: warn
  ```

## 更新与维护

### 代码更新
```bash
# 拉取最新代码
git pull

# 重新构建后端
cd huacai-springboot3
mvn clean package -DskipTests

# 重新构建前端
cd ../huacai-admin-vue3
npm run build:prod
```

### 数据库迁移
- 备份原有数据库
- 执行新的 SQL 脚本
- 验证数据完整性

### 配置文件备份
- 备份 `application.yml`、`application-druid.yml`
- 备份前端环境配置文件

## 联系方式

如有部署问题，请联系:
- 项目作者: 花菜
- 邮箱: huacai@qq.com

---

*最后更新: 2026年4月18日*