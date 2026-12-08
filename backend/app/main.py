"""FastAPI 入口：启动时建表，挂上所有路由。

启动后打开 http://127.0.0.1:8000/docs 就能看到所有接口并直接点着测。
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db import init_db
from app.routers import auth, exams, plan, stats, subjects


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # 第一次启动自动建表
    yield


app = FastAPI(
    title="考期 · 期末复习排程 API",
    version="0.1.0",
    description="移动项目开发期末作品后端",
    lifespan=lifespan,
)

# 小程序和接口不同源，必须放开 CORS，否则会报网络错误
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(exams.router, prefix="/api/exams", tags=["考试"])
app.include_router(subjects.router, prefix="/api/subjects", tags=["科目"])
app.include_router(plan.router, prefix="/api/plan", tags=["计划"])
app.include_router(stats.router, prefix="/api/stats", tags=["统计"])


@app.get("/api/health", tags=["健康检查"], summary="存活检查")
def health():
    return {"ok": True}
