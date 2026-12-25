# Backend image (service "api"). Runs from the image alone: the code is copied in, nothing is mounted.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ backend/
COPY scripts/ scripts/

# Do not run the app as root
RUN useradd --create-home app
USER app

EXPOSE 8000
CMD ["gunicorn", "backend.main:app", "--worker-class", "uvicorn_worker.UvicornWorker", "--workers", "2", "--bind", "0.0.0.0:8000", "--access-logfile", "-"]
