FROM tiangolo/uvicorn-gunicorn-fastapi:python3.8-slim

ENV PYTHONUNBUFFERED True

# Create and set the working directory
WORKDIR /app

# Copy the FastAPI app
COPY ./app /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Install Nginx
RUN apt-get update && \
    apt-get install -y nginx && \
    rm -rf /var/lib/apt/lists/*

# Copy Nginx configuration -> change to Apache
COPY ./nginx.conf /etc/nginx/sites-available/default
