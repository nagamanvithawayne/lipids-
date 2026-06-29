#!/bin/bash

# # Health check for Nginx
# nginx_check() {
#     if service nginx status > /dev/null; then
#         echo "Nginx is running."
#     else
#         echo "Nginx is not running."
#         exit 1
#     fi
# }

script_dir=$(realpath $(dirname $0))

echo "The absolute path to the script is: $script_dir"

# Health check for Node.js
nodejs_check() {
    if command -v node >/dev/null && command -v npm >/dev/null; then
        echo "Node.js and npm are installed."
    else
        echo "Node.js and/or npm are not installed."
        exit 1
    fi
}

# Health check for Python 3.8 and pip
python_check() {
    if command -v python3.8 >/dev/null && command -v pip3 >/dev/null; then
        echo "Python 3.8 and pip are installed."
    else
        echo "Python 3.8 and/or pip are not installed."
        exit 1
    fi
}

# Health check for FastAPI and Uvicorn
fastapi_check() {
    if pip show fastapi uvicorn >/dev/null; then
        echo "FastAPI and Uvicorn are installed."
    else
        echo "FastAPI and/or Uvicorn are not installed."
        exit 1
    fi
}

# Health check for frontend build
frontend_check() {
    if [ -d "/citadel/src/frontend/build" ]; then
        echo "Frontend build successful."
    else
        echo "Frontend build failed."
        exit 1
    fi
}

# Main function
main() {
    echo "Starting Backend health checks..."

    python_check
    fastapi_check

    echo "Backend health checks passed successfully."
}

main
