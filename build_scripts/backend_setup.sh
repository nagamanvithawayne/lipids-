#!/bin/bash

# Update and install necessary packages
apt-get update -y && \
    apt-get install -y \
    curl \
    gnupg \
    wget \
    software-properties-common \
    nginx

echo "Setting up the backend..."

# Install Python 3.8 and pip
apt-get update && apt-get install -y python3.8 python3.8-distutils
wget https://bootstrap.pypa.io/pip/3.8/get-pip.py -O get-pip.py
python3.8 get-pip.py

# Install FastAPI and Uvicorn
pip install fastapi uvicorn

echo "Backend setup is complete."
