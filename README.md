# Sidereus Backend

一个基于 FastAPI 的 AI 简历分析后端服务。

它接收 PDF 简历文件和可选的岗位描述（JD），完成以下流程：

1. 解析 PDF 文本
2. 调用通义千问兼容接口进行结构化分析
3. 输出候选人基础信息、技能、项目经历、匹配分和分析建议
4. 可选使用 Redis/Valkey 对分析结果进行缓存

## 功能特性

- 支持上传 PDF 简历
- 支持附带岗位描述进行匹配分析
- 输出结构化 JSON 结果
- 支持 Redis/Valkey 缓存，减少重复分析开销
- 自带健康检查接口
- 可直接本地运行，也可通过容器部署
- 已接入 `Mangum`，适配函数计算类网关场景

## 技术栈

- Python
- FastAPI
- Uvicorn
- pdfplumber
- OpenAI Python SDK（用于调用 DashScope 兼容接口）
- Redis
- Mangum

## 项目结构

```text
sidereus-backend/
├── app/
│   ├── core/
│   │   └── config.py          # 配置加载
│   ├── services/
│   │   ├── analyzer.py        # AI 分析逻辑
│   │   ├── cache.py           # Redis 缓存逻辑
│   │   └── extractor.py       # PDF 文本提取
│   ├── utils/
│   │   └── common.py          # MD5 与缓存 Key 工具
│   └── main.py                # FastAPI 入口
├── Dockerfile                 # 容器构建文件
├── requirements.txt           # pip 依赖
├── pyproject.toml             # 项目元信息
└── s.yaml                     # 阿里云函数计算部署配置
```

## 运行前准备

### 1. Python 版本

仓库当前存在两处版本信息：

- `pyproject.toml` 中声明 `>=3.14`
- `Dockerfile` 使用 `python:3.10-slim`

如果你是本地开发，建议优先使用仓库现有虚拟环境或与依赖兼容的 Python 版本。
如果你准备长期维护，建议后续统一这两处版本声明。

### 2. 安装依赖

如果你使用虚拟环境：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

如果你已经有可用环境，也可以直接安装：

```bash
pip install -r requirements.txt
```

## 环境变量

项目会从仓库根目录的 `.env` 文件中读取配置，同时也支持系统环境变量。

推荐至少配置以下变量：

```env
DASHSCOPE_API_KEY=your_dashscope_api_key
USE_CACHE=False
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
```

### 配置项说明

| 变量名 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `DASHSCOPE_API_KEY` | 是 | 空 | 通义千问兼容接口 API Key |
| `USE_CACHE` | 否 | `False` | 是否启用 Redis 缓存 |
| `REDIS_HOST` | 否 | `localhost` | Redis 主机 |
| `REDIS_PORT` | 否 | `6379` | Redis 端口 |
| `REDIS_PASSWORD` | 否 | 空 | Redis 密码 |
| `REDIS_DB` | 否 | `0` | Redis 数据库编号 |

### CORS 与基础配置

当前代码中的默认配置包括：

- 项目名：`AI Resume Analyzer`
- API 前缀：`/api/v1`
- CORS：默认允许所有来源 `[*]`

## 本地启动

在项目根目录运行：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 9000 --reload
```

启动后可访问：

- 服务主页：`http://127.0.0.1:9000/`
- Swagger 文档：`http://127.0.0.1:9000/docs`
- ReDoc：`http://127.0.0.1:9000/redoc`

## API 说明

### 1. 健康检查

**请求**

```http
GET /
```

**示例响应**

```json
{
  "status": "online",
  "message": "AI Resume Analyzer API is running",
  "cache_enabled": true
}
```

### 2. 简历分析接口

**请求**

```http
POST /api/v1/analyze
Content-Type: multipart/form-data
```

**表单字段**

| 字段名 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | File | 是 | PDF 简历文件 |
| `jd` | String | 否 | 岗位描述，留空时使用默认技术岗位语境 |

**curl 示例**

```bash
curl -X POST 'http://127.0.0.1:9000/api/v1/analyze' \
  -F 'file=@/path/to/resume.pdf' \
  -F 'jd=负责 Python 后端开发，熟悉 FastAPI、Redis 和云原生部署'
```

**成功响应示例**

```json
{
  "status": "success",
  "cache_hit": false,
  "process_time": "1.28s",
  "data": {
    "basic_info": {
      "name": "张三",
      "phone": "13800000000",
      "email": "zhangsan@example.com",
      "address": "Hangzhou"
    },
    "career_summary": {
      "work_years": "5",
      "education": "本科",
      "expect_salary": "25k-35k"
    },
    "skills": ["Python", "FastAPI", "Redis"],
    "project_experience": [
      {
        "name": "招聘平台",
        "role": "后端开发",
        "summary": "负责用户系统、搜索与简历处理流程"
      }
    ],
    "match_score": 85,
    "analysis_report": {
      "advantages": ["后端经验较完整", "技术栈匹配度较高"],
      "disadvantages": ["业务量化成果不够具体"],
      "suggestion": "可重点面试其高并发接口与缓存设计经验"
    }
  }
}
```

**缓存命中响应特征**

当启用缓存且命中时：

- `cache_hit` 为 `true`
- `process_time` 固定为 `0.00s`

**常见错误情况**

- 上传非 PDF 文件：返回 `400`
- PDF 无法提取有效文本：返回 `422`
- AI 配置错误或模型请求失败：响应体中会带有 `error` / `detail`
- 其他后端异常：返回统一错误结构

## 核心处理流程

接口 `POST /api/v1/analyze` 的处理逻辑如下：

1. 校验上传文件是否为 PDF
2. 读取文件内容并计算 MD5
3. 将文件哈希与 JD 哈希组合成缓存 Key
4. 如果启用了 Redis，则先查缓存
5. 使用 `pdfplumber` 从 PDF 中提取文本
6. 调用 `qwen-plus` 进行结构化分析
7. 成功结果写入 Redis，过期时间为 24 小时
8. 返回结构化 JSON 数据

## 缓存说明

缓存 Key 格式：

```text
resume:v1:<file_md5>:<jd_md5>
```

当前缓存策略：

- 仅在 `USE_CACHE=True` 时启用
- Redis 不可用时自动降级，不影响主流程返回
- 成功分析结果缓存 24 小时

## Docker 运行

仓库自带 `Dockerfile`，默认监听 `9000` 端口。

### 构建镜像

```bash
docker build -t sidereus-backend .
```

### 运行容器

```bash
docker run --rm -p 9000:9000 \
  -e DASHSCOPE_API_KEY=your_dashscope_api_key \
  -e USE_CACHE=False \
  sidereus-backend
```

如果需要连接 Redis，可继续补充：

```bash
docker run --rm -p 9000:9000 \
  -e DASHSCOPE_API_KEY=your_dashscope_api_key \
  -e USE_CACHE=True \
  -e REDIS_HOST=host_or_service_name \
  -e REDIS_PORT=6379 \
  -e REDIS_PASSWORD=your_password \
  -e REDIS_DB=0 \
  sidereus-backend
```

## 部署说明

仓库中的 `s.yaml` 表明该项目已配置阿里云函数计算（FC3）自定义容器部署方式，关键信息包括：

- 区域：`cn-hangzhou`
- 运行时：`custom-container`
- 容器端口：`9000`
- HTTP 触发器：允许 `GET`、`POST`、`OPTIONS`

> 注意：仓库中的部署配置文件包含真实环境变量内容。建议不要将真实密钥、Redis 地址和密码写入版本库，而应改为通过安全的密钥管理或部署平台变量注入。

## 已确认的路由

当前代码中实际注册的路由包括：

- `GET /`
- `POST /api/v1/analyze`
- `GET /docs`
- `GET /redoc`
- `GET /openapi.json`

## 开发建议

### 1. 不要在仓库中提交真实密钥

建议把以下敏感信息从明文配置中移除：

- `DASHSCOPE_API_KEY`
- `REDIS_HOST`
- `REDIS_PASSWORD`

### 2. 统一 Python 版本声明

建议后续统一：

- `pyproject.toml`
- 本地虚拟环境版本
- `Dockerfile`

### 3. 优化错误处理

目前 `main.py` 中的总异常捕获会直接返回字符串化异常内容。若用于生产环境，建议：

- 记录结构化日志
- 对外隐藏内部堆栈和敏感错误信息
- 区分用户错误、依赖错误和系统错误

## 快速自测

启动服务后，可先执行：

```bash
curl http://127.0.0.1:9000/
```

再测试上传接口：

```bash
curl -X POST 'http://127.0.0.1:9000/api/v1/analyze' \
  -F 'file=@./example.pdf' \
  -F 'jd=熟悉 Python、FastAPI、Redis、云部署'
```

## 许可证

当前仓库中未看到明确的许可证文件。如需开源分发，建议补充 `LICENSE`。

