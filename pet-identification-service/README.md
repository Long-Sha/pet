# 宠物识别服务 (Pet Identification Service)

基于 FastAPI 的宠物品种识别服务，为宠物医院系统提供 AI 识别能力。

## 功能特性

- 🐾 宠物品种识别（猫、狗等）
- 📸 支持多种图片格式（JPEG, PNG, WebP）
- ⚡ 快速推理响应
- 🔄 批量识别支持
- 🏥 与宠物医院系统无缝集成
- 📊 详细的识别结果（品种、置信度、备选品种等）

## 系统架构

```
前端 (Uni-app/Web) → Java后端 (Spring Boot) → Python服务 (FastAPI) → AI模型
```

## 安装与运行

### 环境要求

- Python 3.8+
- pip 或 conda

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行服务

#### 开发模式
```bash
python main.py
```

#### 生产模式（使用 Uvicorn）
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### 使用 Docker（推荐）
```bash
# 构建镜像
docker build -t pet-identification-service .

# 运行容器
docker run -p 8000:8000 --name pet-identification pet-identification-service
```

## API 接口

### 健康检查
```
GET /health
```
检查服务状态。

### 宠物识别
```
POST /identify
```
识别单张图片中的宠物品种。

**请求：**
- Content-Type: multipart/form-data
- 参数：`file` (图片文件)

**响应：**
```json
{
  "breed": "金毛寻回犬",
  "confidence": 0.85,
  "pet_type": "狗",
  "processing_time_ms": 120,
  "model_version": "1.0.0",
  "alternative_breeds": [
    {"breed": "拉布拉多犬", "confidence": 0.12},
    {"breed": "德国牧羊犬", "confidence": 0.03}
  ],
  "additional_info": {
    "image_size": "800x600",
    "color_mode": "RGB"
  }
}
```

### 批量识别
```
POST /identify/batch
```
批量识别多张图片。

## 配置说明

### 环境变量
```bash
# 服务端口
PORT=8000

# 模型路径（可选）
MODEL_PATH=/path/to/model.pth

# 日志级别
LOG_LEVEL=INFO
```

### 配置文件
可以在 `main.py` 中修改服务配置。

## 模型说明

当前使用模拟模型进行演示。要使用真实模型：

1. 准备训练好的 PyTorch 或 TensorFlow 模型
2. 将模型文件放置在 `models/` 目录下
3. 修改 `model.py` 中的 `_load_model()` 方法加载真实模型
4. 修改 `_simulate_prediction()` 方法为实际推理

### 支持的宠物品种
- 狗：金毛寻回犬、拉布拉多犬、德国牧羊犬、贵宾犬、柯基犬
- 猫：暹罗猫、英国短毛猫、波斯猫、布偶猫、美国短毛猫等

## 与 Java 后端集成

### Java 配置
在 `application.yml` 中配置：
```yaml
pet:
  identification:
    python-service-url: http://localhost:8000
    connect-timeout: 10000
    read-timeout: 30000
    max-file-size: 10485760
    enabled: true
```

### Java API 端点
- `POST /ai/pet/identify` - 识别宠物
- `POST /ai/pet/identify/batch` - 批量识别
- `GET /ai/pet/health` - 健康检查

## 开发指南

### 项目结构
```
pet-identification-service/
├── main.py              # FastAPI 主应用
├── model.py             # 宠物识别模型
├── requirements.txt     # Python 依赖
├── Dockerfile          # Docker 配置
├── README.md           # 说明文档
└── models/             # 模型文件目录（可选）
```

### 添加新模型
1. 将模型文件放入 `models/` 目录
2. 在 `model.py` 中实现新的模型类
3. 更新 `PetIdentificationModel` 类以使用新模型
4. 测试识别准确性和性能

## 测试

### 单元测试
```bash
python -m pytest tests/
```

### API 测试
使用 curl 测试：
```bash
# 健康检查
curl http://localhost:8000/health

# 宠物识别
curl -X POST -F "file=@test_image.jpg" http://localhost:8000/identify
```

## 性能优化

1. **模型优化**：
   - 使用 ONNX 或 TensorRT 加速推理
   - 量化模型减小内存占用

2. **服务优化**：
   - 启用模型缓存
   - 使用异步处理
   - 配置合理的 worker 数量

3. **部署优化**：
   - 使用 GPU 加速
   - 配置负载均衡
   - 启用服务监控

## 故障排除

### 常见问题

1. **服务无法启动**
   - 检查端口占用：`netstat -tuln | grep 8000`
   - 检查 Python 版本：`python --version`

2. **模型加载失败**
   - 检查模型文件路径
   - 验证模型文件完整性
   - 检查依赖库版本

3. **识别准确率低**
   - 确保输入图像质量
   - 检查模型是否支持该品种
   - 考虑重新训练或微调模型

### 日志查看
```bash
# 查看服务日志
tail -f logs/service.log

# 查看错误日志
grep ERROR logs/service.log
```

## 版本历史

- v1.0.0 (2024-01-01): 初始版本，支持基本宠物识别功能
- v1.1.0 (计划中): 支持真实深度学习模型
- v1.2.0 (计划中): 支持更多宠物品种和类型

## 许可证

MIT License

## 联系与支持

如有问题或建议，请通过以下方式联系：
- 项目 GitHub Issues
- 电子邮件：support@example.com