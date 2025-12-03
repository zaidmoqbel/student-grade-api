# Use a small Python image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies (optional, but good practice)
RUN apt-get update && apt-get install -y \
    build-essential \
 && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project
COPY . .

# Expose port (Cloud Run will set $PORT)
ENV PORT=8080

# Command to run the app
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
