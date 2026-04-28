# GeoRag

本地多用户 Web RAG 系统：Vue 3 + FastAPI + Celery + MySQL + Redis + Qdrant + Ollama。

当前能力覆盖账号鉴权、会话持久化、流式聊天、知识库 CRUD、PDF 上传、异步解析入库、BGE-M3 向量化、Qdrant 检索、BM25 缓存、RRF 融合、可选 rerank、引用溯源和 QA 辅助检索。

## 系统结构

```text
D:\GeoRag
├─ backend\              FastAPI API、Celery worker、RAG/解析/向量服务
├─ frontend\             Vue 3 + Vite + Pinia 前端
├─ docker\               MySQL / Redis / Qdrant compose 配置
└─ mineru_out\           MinerU 解析输出目录
```

## 先决条件

- Windows + Docker Desktop
- Python/Conda 环境，例如 `D:\anaconda3\envs\geogemma`
- Node.js 18+
- 本机 Ollama，并已拉取模型：

```powershell
ollama pull bge-m3:latest
ollama pull gemma3:4b
```

## 启动

基础服务：

```powershell
cd D:\GeoRag\docker
docker compose up -d
```

后端 API：

```powershell
conda activate geogemma
cd D:\GeoRag\backend
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Celery worker：

```powershell
conda activate geogemma
cd D:\GeoRag\backend
celery -A app.workers.celery_app worker --loglevel=info --pool=solo
```

前端：

```powershell
cd D:\GeoRag\frontend
npm install
npm run dev
```

访问：

- 前端：http://127.0.0.1:5173
- Swagger：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

## 主要 API

- 鉴权：`POST /api/v1/auth/register`、`POST /api/v1/auth/login`、`GET /api/v1/users/me`
- 模型：`GET /api/v1/models`
- 会话：`GET|POST|PATCH|DELETE /api/v1/conversations`
- 消息：`GET /api/v1/conversations/{id}/messages`
- 聊天：`POST /api/v1/chat/stream`
- 知识库：`GET|POST /api/v1/kb`、`GET|PATCH|DELETE /api/v1/kb/{id}`
- 文档：`GET /api/v1/documents?kb_id=...`、`POST /api/v1/documents/upload?kb_id=...`
- Chunks：`GET /api/v1/chunks?document_id=...`
- QA：`GET /api/v1/qa`、`DELETE /api/v1/qa/{id}`、`POST /api/v1/kb/{id}/qa/generate`

## 维护要点

- RAG 检索会先校验用户对知识库的读取权限。
- BM25 索引按知识库缓存，文档入库、重建、删除后必须失效缓存。
- Qdrant 和 Ollama 客户端使用长连接复用，减少热路径连接开销。
- `debug=true` 不再自动开启 SQL echo；如需 SQL 日志，设置 `DB_ECHO=true`。
- 本地代理可能影响 Ollama/Qdrant/Redis/MySQL，启动时会自动设置 `NO_PROXY` 覆盖本机地址。
