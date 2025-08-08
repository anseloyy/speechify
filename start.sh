#!/bin/bash
# Speechify - Comprehensive startup script for Raspberry Pi deployment
# Created: $(date +"%Y-%m-%d")

# Print a colored status message
print_status() {
    local COLOR='\033[1;36m'  # Cyan
    local NC='\033[0m'        # No Color
    echo -e "${COLOR}[SPEECHIFY]${NC} $1"
}

print_error() {
    local COLOR='\033[1;31m'  # Red
    local NC='\033[0m'        # No Color
    echo -e "${COLOR}[ERROR]${NC} $1"
}

print_success() {
    local COLOR='\033[1;32m'  # Green
    local NC='\033[0m'        # No Color
    echo -e "${COLOR}[SUCCESS]${NC} $1"
}

# Function to check if running on a Raspberry Pi
is_raspberry_pi() {
    if grep -q "Raspberry Pi" /proc/cpuinfo || grep -q "BCM2708\|BCM2709\|BCM2710\|BCM2835\|BCM2836\|BCM2837\|BCM2711" /proc/cpuinfo; then
        return 0  # True
    else
        return 1  # False
    fi
}

# Change to script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if running on Raspberry Pi
if is_raspberry_pi; then
    print_status "Running on Raspberry Pi - enabling Pi mode"
    export PI_MODE=true
    
    # Check GPIO permissions
    if [ -e /dev/gpiomem ]; then
        if [ ! -w /dev/gpiomem ]; then
            print_status "Fixing GPIO permissions..."
            sudo chmod 666 /dev/gpiomem || print_error "Failed to set GPIO permissions. Some hardware features may not work."
        else
            print_status "GPIO permissions look good"
        fi
    else
        print_error "GPIO interface not found at /dev/gpiomem. Is SPI enabled in raspi-config?"
    fi
    
    # Check for required packages
    if ! command -v python3-config &> /dev/null || ! pip3 show gpiozero &> /dev/null; then
        print_status "Installing required Raspberry Pi packages..."
        sudo apt-get update
        sudo apt-get install -y python3-gpiozero python3-rpi.gpio
    fi
else
    print_status "Not running on Raspberry Pi - using standard mode"
    export PI_MODE=false
fi

# Generate SSL certificates if they don't exist
if [ ! -f cert.pem ] || [ ! -f key.pem ]; then
    print_status "Generating SSL certificates for HTTPS..."
    
    # Create directory for certificates if it doesn't exist
    mkdir -p certs
    
    # Check if openssl is installed
    if ! command -v openssl &> /dev/null; then
        print_status "Installing OpenSSL..."
        sudo apt-get update
        sudo apt-get install -y openssl
    fi
    
    # Generate self-signed certificates
    openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365 -subj "/CN=localhost" || print_error "Failed to generate SSL certificates"
    
    print_success "SSL certificates generated successfully"
else
    print_status "SSL certificates already exist, using existing files"
fi

# Check if Docker is available and start LibreTranslate
if command -v docker &> /dev/null; then
    print_status "Docker detected - checking LibreTranslate container"
    
    # Check if docker service is running
    if ! docker info &>/dev/null; then
        print_status "Starting Docker service..."
        sudo systemctl start docker || print_error "Failed to start Docker service"
    fi
    
    # Check if LibreTranslate is already running
    if ! curl -s http://localhost:5555/languages &>/dev/null; then
        print_status "Starting LibreTranslate container..."
        
        # Check if there's an existing LibreTranslate container
        if docker ps -a | grep -q "libretranslate"; then
            CONTAINER_ID=$(docker ps -a | grep libretranslate | awk '{print $1}')
            print_status "Removing old LibreTranslate container..."
            docker rm -f $CONTAINER_ID &>/dev/null
        fi
        
        # Start a new LibreTranslate container
        docker run -d -p 5555:5000 libretranslate/libretranslate
        
        print_status "Waiting for LibreTranslate to initialize..."
        # Wait up to 30 seconds for LibreTranslate to start
        for i in {1..30}; do
            if curl -s http://localhost:5555/languages &>/dev/null; then
                print_success "LibreTranslate is running"
                break
            fi
            
            if [ $i -eq 30 ]; then
                print_error "LibreTranslate failed to start in time"
            fi
            
            sleep 1
        done
    else
        print_status "LibreTranslate is already running"
    fi
else
    print_error "Docker not found - translations will use offline mode only"
fi

# Create a Python virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_status "Creating Python virtual environment..."
    python3 -m venv venv || print_error "Failed to create virtual environment"
fi

# Activate the virtual environment
print_status "Activating virtual environment..."
source venv/bin/activate

# Install required packages if not already installed
if ! pip show flask &>/dev/null; then
    print_status "Installing required Python packages..."
    pip install -r dependencies.txt || print_error "Failed to install required packages"
else
    print_status "Required packages already installed"
fi

# Start the application with SSL
print_status "Starting Speechify application with SSL..."
print_status "The application will be available at https://localhost:5000"
print_status "To stop the application, press Ctrl+C"
print_status "-------------------------------------------"

# Run the application
python3 main.py --debug

# Deactivate virtual environment on exit
deactivate