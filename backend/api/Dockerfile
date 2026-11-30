FROM python:3.12.10-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --system appgroup && \
    useradd --system --gid appgroup appuser

COPY api/api_pedidos.py .

USER appuser

EXPOSE 5000

CMD ["python", "api_pedidos.py"]
