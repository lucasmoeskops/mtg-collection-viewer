FROM python:3.13.18-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /updater
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN useradd --system --uid 1001 updater
USER updater

# Price files are mounted at /prices (PRICES_DIR in .env)
ENTRYPOINT ["python", "manage.py"]
