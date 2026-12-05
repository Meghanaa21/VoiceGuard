
FROM python:3.11.11-slim

WORKDIR /app

COPY requirements-lock.txt .

RUN pip install --no-cache-dir --require-hashes -r requirements-lock.txt

COPY src ./src
COPY config ./config

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
