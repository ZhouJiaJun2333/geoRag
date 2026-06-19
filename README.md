# 赣书院·智典 (ShuyuanRAG)

江西（江右）书院图文问答系统：Vue 3 + FastAPI + Celery + MySQL + Redis。检索一本约 70 所书院、141 页的高清图文志，按书院名做 BM25 关键词检索，并把命中书院的文字与高清配图一并交给**小米 MiMo 多模态大模型**作答。答案下方以卡片展示相关书院图片，可点击放大。

> 本项目由地质探矿 RAG 系统 **GeoRag** 改造而来，保留了多用户鉴权、会话持久化、知识库 CRUD、PDF 异步解析入库（MinerU）、BM25 检索、引用溯源等能力；生成模型从本地 Ollama 切换为 MiMo 云端多模态 API。

## 关键变化

- **大模型**：不再使用本地 Ollama / gemma3。改用 **MiMo `mimo-v2.5`**（Anthropic Messages API，`https://api.xiaomimimo.com/anthropic/v1/messages`）。注意：`mimo-v2.5` 才是**全模态(可识图)**，`mimo-v2.5-pro` 仅文本，图文务必用 `mimo-v2.5`。由 `LLM_PROVIDER` 开关控制，仍可切回 `ollama`。
- **检索**：关闭向量检索（`RAG_VECTOR_ENABLED=false`），改为 **BM25 关键词 + 书院名加权**（见 `app/services/academies.py`），无需任何本地 embedding 模型，也无需 Qdrant。单域书本场景关闭了语义门控（`RAG_GATE_ENABLED=false`）。
- **图文**：MinerU 解析出的每页配图随入库写进 `chunk.meta.images`；检索命中后，图片以 web URL 回传前端展示，并将其中若干张 base64 交给 MiMo 多模态识图。图片经 `/api/v1/assets/mineru/...` 静态服务。

## 先决条件

- Windows + Docker Desktop（MySQL / Redis）
- Python/Conda 环境（如 `D:\anaconda3\envs\geogemma`），已装 `backend/requirements.txt` 与 MinerU
- Node.js 18+
- **MiMo Api Key**：到 https://platform.xiaomimimo.com 申请 / 重置，通过环境变量注入，切勿写入代码或提交 git。

## 配置

复制并编辑 `backend/.env`（已预置书院默认值），重点：

```dotenv
LLM_PROVIDER=mimo
DEFAULT_CHAT_MODEL=mimo-v2.5     # 全模态可识图；勿用 mimo-v2.5-pro(仅文本)
MIMO_MODEL=mimo-v2.5
MIMO_API_KEY=        # ← 填入你重置后的新 Key（或用环境变量 MIMO_API_KEY 注入）
RAG_VECTOR_ENABLED=false
RAG_GATE_ENABLED=false
MINERU_OUTPUT_DIR=D:/workplace/GeoRag/mineru_out
ACADEMY_IMAGES_DIR=D:/workplace/GeoRag/academy_images
```

PowerShell 注入 Key（推荐，不落盘）：

```powershell
$env:MIMO_API_KEY="你的新Key"
```

## 启动

基础服务（MySQL / Redis）：

```powershell
cd D:\workplace\GeoRag\docker
docker compose up -d
```

后端 API：

```powershell
conda activate geogemma
cd D:\workplace\GeoRag\backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Celery worker（PDF 解析入库）：

```powershell
conda activate geogemma
cd D:\workplace\GeoRag\backend
celery -A app.workers.celery_app worker --loglevel=info --pool=solo
```

前端：

```powershell
cd D:\workplace\GeoRag\frontend
npm install
npm run dev
```

访问：

- 前端：http://127.0.0.1:5173
- Swagger：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

## 录入书院语料

1. 登录后新建一个知识库（KB）。
2. 把 `pdf/` 下的 11 个分卷依次上传到该 KB（`POST /api/v1/documents/upload?kb_id=...` 或前端上传入口）。
3. Celery worker 会逐个 MinerU 解析 → 分块 → 写库（含每页配图路径），无需 embedding。
4. 入库完成后，在聊天页打开 RAG、勾选该 KB，即可问答。例如「白鹿洞书院的历史」，答案末尾会标注 `[n]` 引用，下方出现该书院的高清配图。

> 旧的 `mineru_out/`、`kb_1`、`kb_3` 是地质语料残留，可删除。

### 自备书院图片（推荐）

除了从 PDF 自动抽取的配图，你可以放入手工整理的高清图，质量更可控。把目录指向 `ACADEMY_IMAGES_DIR`（默认 `D:/workplace/GeoRag/书院文化图片`）即可——**无需按书院重整目录**：系统会递归遍历该目录，按书院名在「文件路径」里做子串匹配。书院名出现在文件名或父目录里都行，例如：

```
书院文化图片/
  组织拍摄了江西遗存书院/吉安科山书院.JPG          # 文件名含"科山书院"
  组织拍摄了江西遗存书院/江西四大书院/白鹿洞书院/...  # 父目录含"白鹿洞书院"
  组织画家绘制了十大书院事件图/潋江书院与红色故土.jpg # 事件画也会被"潋江书院"命中
```

当用户问题点名某书院时，系统取所有路径含该名的图，在答案下方展示，并把其中若干张交给 MiMo 识图（**放好图即生效，无需重启或入库**）。书院名录见 `app/services/academies.py`。

## 维护要点

- 生成走 MiMo 云端，注意 Api Key 配额与网络；连接失败会在 SSE `error` 事件返回。
- BM25 索引按知识库缓存，文档入库 / 删除后会自动失效缓存。
- 图片静态目录由 `MINERU_OUTPUT_DIR` 决定，挂载在 `/api/v1/assets/mineru`，经前端 `/api` 代理访问。
- 如需切回本地模型：设 `LLM_PROVIDER=ollama`、`RAG_VECTOR_ENABLED=true`，并按需启动 Ollama / Qdrant。
