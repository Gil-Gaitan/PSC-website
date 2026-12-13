# Production image: gunicorn serves the Flask app on port 5000.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Update system packages and install security updates
RUN apt-get update && apt-get upgrade -y && apt-get clean && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files (.dockerignore keeps out git and local files)
COPY . .

# Run as an unprivileged user
RUN useradd --system --uid 10001 --no-create-home app
USER app

EXPOSE 5000

# gunicorn, not Flask's development server: never run debug mode in production.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:app"]
