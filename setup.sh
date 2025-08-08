#!/bin/bash

# Speechify - Setup Script for Raspberry Pi 5
# This script will install all required dependencies and set up the application

echo "==================== SPEECHIFY SETUP ===================="
echo "Setting up Speechify - Multilingual Voice Translation System"
echo "=========================================================="

# Check if running on Raspberry Pi
if ! grep -q "Raspberry Pi" /proc/device-tree/model 2>/dev/null; then
    echo "WARNING: This script is designed for Raspberry Pi. Some features may not work correctly on other devices."
    sleep 3
fi

# Create directory structure
echo "Creating directory structure..."
mkdir -p models
mkdir -p logs

# Install system dependencies
echo "Installing system dependencies..."
sudo apt-get update
sudo apt-get install -y \
    python3-pip \
    python3-venv \
    portaudio19-dev \
    libespeak-dev \
    espeak \
    ffmpeg \
    libatlas-base-dev \
    docker.io \
    docker-compose

# Check if docker was installed correctly and start it
if command -v docker &>/dev/null; then
    echo "Docker installed successfully"
    sudo systemctl enable docker
    sudo systemctl start docker
    # Add current user to docker group to avoid using sudo with docker
    sudo usermod -aG docker $USER
    echo "Added user to docker group. You may need to log out and back in for changes to take effect."
else
    echo "ERROR: Docker installation failed. Please install Docker manually."
    exit 1
fi

# Create and activate Python virtual environment
echo "Setting up Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r dependencies.txt

# Install Whisper for offline speech recognition
echo "Installing Whisper for offline speech recognition..."
pip install openai-whisper

# Install llama-cpp-python for offline AI assistant
echo "Installing llama-cpp-python for offline AI assistant..."
CMAKE_ARGS="-DLLAMA_BLAS=ON -DLLAMA_BLAS_VENDOR=OpenBLAS" pip install llama-cpp-python==0.2.25

# Download LLM model for offline AI
echo "Setting up LLM model download..."
mkdir -p models
echo "Please download a GGUF model to models/llama2-7b-chat.Q4_K_M.gguf"
echo "You can find models at https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF/tree/main"
echo "Recommended: llama-2-7b-chat.Q4_K_M.gguf for good balance of performance and size on Raspberry Pi"

# Setup environment variables
echo "Setting up environment variables..."
cat > .env << EOF
# Speechify Environment Variables
FLASK_APP=main.py
FLASK_ENV=production
PORT=5000
HOST=0.0.0.0
LIBRETRANSLATE_URL=http://localhost:5000/translate
EOF

# Set up LibreTranslate in Docker
echo "Setting up LibreTranslate in Docker..."
cat > docker-compose.yml << EOF
version: '3'
services:
  libretranslate:
    image: libretranslate/libretranslate
    restart: always
    ports:
      - "5555:5000"
    environment:
      LT_THREADS: 4
      LT_LOAD_ONLY: en,tl,ko
    volumes:
      - libretranslate-data:/app/libretranslate/data
    command: --host 0.0.0.0 --char-limit 5000 --req-limit 100

volumes:
  libretranslate-data:
EOF

# Update translation service to use local LibreTranslate
sed -i 's|self.api_url = "https://translate.terraprint.co/translate"|self.api_url = "http://localhost:5555/translate"|g' services/translation_service.py

# Start LibreTranslate in Docker
echo "Starting LibreTranslate container..."
sudo docker-compose up -d

# Install systemd service files for auto-start
echo "Installing systemd service files for automatic startup..."
sudo cp libretranslate.service /etc/systemd/system/
sudo cp speechify.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable libretranslate.service
sudo systemctl enable speechify.service

echo "=========================================================="
echo "Setup complete! Speechify has been installed successfully."
echo ""
echo "To start the services now:"
echo "sudo systemctl start libretranslate.service"
echo "sudo systemctl start speechify.service"
echo ""
echo "To check status:"
echo "sudo systemctl status libretranslate.service"
echo "sudo systemctl status speechify.service"
echo ""
echo "The services will start automatically on boot."
echo "Access the application at http://localhost:5000 or http://YOUR_PI_IP:5000"
echo ""
echo "For manual operation:"
echo "1. Run: source venv/bin/activate"
echo "2. Run: gunicorn --bind 0.0.0.0:5000 --workers 2 main:app"
echo ""
echo "To stop services:"
echo "sudo systemctl stop speechify.service"
echo "sudo systemctl stop libretranslate.service"
echo "=========================================================="