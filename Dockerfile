FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_HOST=0.0.0.0 \
    FLASK_PORT=5000 \
    FLASK_DEBUG=false \
    CAMPUSFLOW_ENV=production \
    CAMPUSFLOW_VERSION=1.0.0 \
    CAMPUSFLOW_COLOR=standard \
    CAMPUSFLOW_DB_PATH=/app/instance/campusflow.db \
    CAMPUSFLOW_LOG_DIR=/app/logs \
    CAMPUSFLOW_LOG_LEVEL=INFO

WORKDIR /app

RUN addgroup --system appgroup \
    && adduser --system --ingroup appgroup --uid 10001 appuser

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY app.py ./
COPY app/ ./app/

RUN mkdir -p /app/instance /app/logs \
    && chown -R appuser:appgroup /app

USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/health', timeout=3)" || exit 1

CMD ["python", "app.py"]
