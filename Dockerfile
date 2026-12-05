
FROM python:3.11.11-slim

WORKDIR /app

COPY requirements-lock.txt .

RUN pip install --no-cache-dir --require-hashes -r requirements-lock.txt

COPY src ./src
COPY config ./config
COPY scripts ./scripts
COPY sample_data ./sample_data

EXPOSE 8000

# Default: execute the complete sample-data demonstration
CMD ["python", "scripts/run_demo.py"]
