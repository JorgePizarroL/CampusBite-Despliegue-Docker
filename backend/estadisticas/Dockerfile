FROM python:3.12.10-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --system appgroup && useradd --system --gid appgroup appuser

COPY estadisticas/ms_estadisticas.py .

USER appuser
EXPOSE 5002
CMD ["python", "ms_estadisticas.py"]

