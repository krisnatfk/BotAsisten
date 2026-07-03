FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for matplotlib and psycopg2
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run alembic upgrade then start the bot
CMD ["sh", "-c", "alembic upgrade head && python -m app.main"]
