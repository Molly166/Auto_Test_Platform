from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from database import engine, Base
from models import TestCase, ExecutionRecord, Task
from routers import test_cases, execution_records, tasks as tasks_router

# 错误响应也返回 CORS 头，否则浏览器会只显示 CORS 错误而看不到真实原因
CORS_HEADERS = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "*", "Access-Control-Allow-Headers": "*"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时创建表，并确保 execution_records 有 task_id 列（兼容旧表）"""
    Base.metadata.create_all(bind=engine)
    # 若表是早期建的，可能缺少 task_id 列，补上
    try:
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE execution_records ADD COLUMN task_id INT NULL"))
    except Exception:
        pass  # 列已存在或表不存在，忽略
    yield
    # 关闭时清理（可选）


app = FastAPI(lifespan=lifespan)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """未捕获异常时返回 500 且带 CORS 头，便于前端看到真实错误"""
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc), "type": type(exc).__name__},
        headers=CORS_HEADERS,
    )


# 允许前端跨域（开发环境：允许任意 origin，避免 CORS 拦截）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

app.include_router(test_cases.router)
app.include_router(execution_records.router)
app.include_router(tasks_router.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}

