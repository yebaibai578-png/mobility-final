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
    _run_migrations()


def _run_migrations() -> None:
    """最小迁移：create_all 只建新表，不会给已有的表加列，这里手动补。

    目前只处理一种情况：tasks 表缺 actual_minutes 列（老数据库升级用）。
    数据量小、SQLite 不支持复杂迁移，所以用 PRAGMA 查列 + ALTER TABLE 就够了。
    """
    with engine.connect() as conn:
        columns = [row[1] for row in conn.exec_driver_sql("PRAGMA table_info(tasks)")]
        if "actual_minutes" not in columns:
            conn.exec_driver_sql("ALTER TABLE tasks ADD COLUMN actual_minutes INTEGER")
            conn.commit()


def get_session():
    """每次请求开一个会话，用完自动关闭（FastAPI 依赖注入用）。"""
    with Session(engine) as session:
        yield session
