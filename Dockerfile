FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8080

# Set environment variables
ENV PORT=8080
ENV FLASK_APP=api_server.py
ENV PYTHONUNBUFFERED=1

# Run the application with increased timeout and graceful shutdown
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 120 --graceful-timeout 120 --log-level info api_server:app
