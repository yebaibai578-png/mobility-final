@echo off
chcp 65001 >nul
cd /d %~dp0

if not exist .venv (
    echo [1/3] 创建虚拟环境...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    echo [2/3] 安装依赖...
    pip install -r requirements.txt
) else (
    call .venv\Scripts\activate.bat
)

if not exist app.db (
    echo [3/3] 灌演示数据...
    python seed.py
)

echo.
echo 服务启动中：http://127.0.0.1:8000/docs
echo 按 Ctrl+C 停止
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
