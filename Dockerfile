# Dockerfile for Nada Flask Active Project

# Use the official Python image based on the project's runtime.txt version
FROM python:3.13.5-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PIP_NO_CACHE_DIR=1 \
    PORT=5000

# Create and set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first (for better caching)
COPY requirements.txt .

# Upgrade pip and install dependencies
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copy project files
COPY . .

# Expose the application port
EXPOSE 5000

# Create non-root user for security
RUN useradd -m -u 1000 appuser \
    && mkdir -p /app/instance \
    && chown -R appuser:appuser /app

USER appuser

# Default command
CMD ["gunicorn", "wsgi:app", "--config", "gunicorn.conf.py"]