# Dockerfile (opsional): membungkus aplikasi dalam kontainer.
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 APP_ENV=production DATA_DIR=/data
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home tiket && mkdir /data && chown tiket /data
USER tiket
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "wsgi:app"]
