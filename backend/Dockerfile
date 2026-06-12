FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY quellwerk ./quellwerk
COPY data/corpus ./data/corpus
ENV QUELLWERK_DB=/data/quellwerk.db HF_HOME=/data/hf-cache
EXPOSE 8810
# build the index on first start (db missing), then serve
CMD ["sh", "-c", "[ -f /data/quellwerk.db ] || python -m quellwerk.api.main; exec uvicorn quellwerk.api.main:app --host 0.0.0.0 --port 8810"]
