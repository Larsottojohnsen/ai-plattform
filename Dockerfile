FROM python:3.11-slim

WORKDIR /app

# Installer systemavhengigheter
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Kopier og installer Python-avhengigheter
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kopier prosjektkode
COPY . .

# Eksponer API-port
EXPOSE 8000

# Standard kommando: kjør API-server
CMD ["uvicorn", "api.server:app", "--host", "0.0.0.0", "--port", "8000"]
