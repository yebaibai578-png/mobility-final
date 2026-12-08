"""数据库连接与会话。SQLite 单文件，删掉 app.db 就重置。"""

from sqlmodel import Session, SQLModel, create_engine

from app.config import DATABASE_URL

# check_same_thread=False：FastAPI 是多线程的，SQLite 默认禁止跨线程复用连接
engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False},
)


def init_db() -> None:
    """建表。导入 models 是为了让 SQLModel 知道有哪些表。"""
    from app import models  # noqa: F401

    SQLModel.metadata.create_all(engine)


def get_session():
    """每次请求开一个会话，用完自动关闭（FastAPI 依赖注入用）。"""
    with Session(engine) as session:
        yield session
