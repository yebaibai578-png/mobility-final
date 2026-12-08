FROM python:3.12-slim

WORKDIR /app

# 先拷依赖清单，充分利用镜像层缓存
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY seed.py .

ENV DATABASE_URL=sqlite:////data/app.db

EXPOSE 8000

# 必须监听 0.0.0.0，否则容器外访问不到
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
