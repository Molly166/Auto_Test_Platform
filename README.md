# 自动化测试平台

接口自动化测试平台，支持用例管理、单条/批量执行（含异步队列）、执行记录与报告。

## 技术栈

- **后端**：Python + FastAPI + SQLAlchemy + MySQL + Celery + Redis
- **前端**：Vue 3 + Vite + Vue Router

## 快速启动

### 0. 准备 MySQL 与 Redis

- **MySQL**：创建数据库 `auto_test_platform`（见下方 SQL）。
- **Redis**：本地安装并启动 Redis（批量异步执行依赖，默认 `localhost:6379`）。

```sql
CREATE DATABASE auto_test_platform DEFAULT CHARACTER SET utf8mb4;
```

如需修改连接信息，可复制 `backend/.env.example` 为 `backend/.env`，或设置环境变量（含 `MYSQL_*`、`REDIS_*`）。  
**注意**：`.env` 已加入 `.gitignore`，切勿提交到 Git，避免泄露数据库密码等敏感信息。

### 1. 启动后端 API

```bash
cd backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt   # 首次需安装新依赖（含 celery）
uvicorn main:app --reload --port 8000
```

启动时会自动创建 `test_cases`、`execution_records`、`tasks` 表。  
后端地址：http://localhost:8000  
API 文档：http://localhost:8000/docs

### 2. 启动 Celery Worker（批量异步执行）

在**另一个终端**、同一虚拟环境下执行：

```bash
cd backend
.\venv\Scripts\Activate.ps1
celery -A celery_app worker -l info --pool=solo
```

> **Windows 用户**：必须加 `--pool=solo`，否则会报 `PermissionError: 拒绝访问`（prefork 多进程在 Windows 上有兼容问题）。Linux/Mac 可省略。

保持 Worker 运行；前端「批量执行」会投递任务到 Redis，由 Worker 消费并写回执行记录。

### 3. 启动前端

```bash
cd frontend
npm install   # 首次需要
npm run dev
```

前端地址：http://localhost:5173

### 4. 验证联调

打开 http://localhost:5173 ，页面应显示「后端状态：ok」。  
用例管理页勾选多条用例点击「批量执行」会走异步队列（需 Celery Worker 已启动）。

## 接口说明

### 用例 CRUD

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/test-cases | 获取用例列表 |
| GET | /api/test-cases/{id} | 获取单个用例 |
| POST | /api/test-cases | 创建用例 |
| PUT | /api/test-cases/{id} | 更新用例 |
| DELETE | /api/test-cases/{id} | 删除用例 |

### 执行与记录

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/test-cases/{id}/run | 执行单条用例（同步） |
| POST | /api/test-cases/run-batch | 批量执行（同步，小量时可用） |
| GET | /api/test-cases/{id}/records | 获取该用例最近 50 条执行记录 |
| GET | /api/execution-records | 执行记录列表（报告页），可选 `?limit=100`、`?case_id=1` |

### 异步任务（Celery + Redis）

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/tasks/run-batch | 提交批量执行任务，返回 `{ "task_id": 1 }` |
| GET | /api/tasks/{task_id} | 查询任务状态与进度；完成后含 `results` 列表 |

创建用例请求体示例：

```json
{
  "name": "获取用户列表",
  "url": "https://jsonplaceholder.typicode.com/users",
  "method": "GET",
  "expected_status": 200
}
```

---

## 推送到 GitHub

1. **确认敏感文件未被跟踪**（重要）  
   在项目根目录执行：  
   `git status`  
   确认列表里**没有** `backend/.env`。若有，先执行：  
   `git rm --cached backend/.env`  
   再提交一次，确保 .env 不再被跟踪。

2. **初始化并提交**（若尚未初始化）：  
   ```bash
   git init
   git add .
   git commit -m "feat: 自动化测试平台 - 用例管理/执行/报告/异步队列"
   ```

3. **在 GitHub 新建仓库**（网页操作）  
   不要勾选「Add a README」，避免冲突。

4. **添加远程并推送**：  
   ```bash
   git remote add origin https://github.com/你的用户名/仓库名.git
   git branch -M main
   git push -u origin main
   ```
