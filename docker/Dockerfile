# Use official Python 3.10 slim image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PHISHGUARD_API_URL=http://localhost:8000

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app/ ./app/
COPY ml/ ./ml/
COPY models/ ./models/
COPY dataset/ ./dataset/
COPY pyproject.toml .
COPY docker/entrypoint.sh /entrypoint.sh

# Make entrypoint script executable
RUN chmod +x /entrypoint.sh

# Expose Streamlit port (Hugging Face Spaces default: 7860) and FastAPI port (8000)
EXPOSE 7860 8000

# Entrypoint command
ENTRYPOINT ["/entrypoint.sh"]
