> 🎓 **Capstone Project — Bachelor of Science in Computer Engineering, Class of 2025**

This project, **Speechify**, is my final-year capstone, developed to create a cost-effective, multilingual voice translation kiosk using a **Raspberry Pi 5**. The system provides both online and offline speech recognition, translation, and AI-based assistance in English, Filipino, and Korean.  

Due to cost constraints, the kiosk uses **physical push buttons** connected via GPIO instead of a touchscreen, allowing users to interact with the system intuitively in public or semi-public environments like clinics, schools, airports and government offices.

# Speechify - Multilingual Voice Translation System

A multilingual voice-to-text, AI translation, and text-to-speech system designed for both online and offline use on Raspberry Pi, with support for English, Filipino (Tagalog), and Korean languages.

## Features

- **Speech Recognition**: Convert spoken language to text using both online (Google STT) and offline (Whisper) engines
- **Language Translation**: Translate between English, Filipino, and Korean using both online (Google Translate) and LibreTranslate
- **Text-to-Speech**: Convert text to speech using both online and offline TTS engines
- **AI Assistant**: Chat with an offline-capable AI assistant in multiple languages
- **Offline Mode**: Full functionality even without an internet connection
- **Responsive UI**: Clean interface that works well on both desktop and mobile devices
- **Dark/Light Mode**: Toggle between dark and light themes
- **Hardware Controls**: Support for physical buttons and motion sensors on Raspberry Pi
- **System Monitoring**: Real-time CPU and memory usage monitoring
- **Network Status**: Automatic detection of online/offline status

## Requirements

- Raspberry Pi 5 (or 4 with at least 4GB RAM)
- Raspberry Pi OS (64-bit recommended)
- Microphone (USB or built-in)
- Speakers or headphones
- Internet connection (for initial setup and online features)
- 16GB+ microSD card
- Optional: Pushbuttons and PIR motion sensor for hardware controls

## Quick Start Guide

If you just want to get started quickly, run:

```bash
# Clone the repository
git clone https://github.com/yourusername/speechify.git
cd speechify

# Make the start script executable
chmod +x start.sh

# Run the application with full setup
./start.sh
```

The application will be available at `https://localhost:5000` (note the HTTPS which enables microphone access).

## Detailed Installation Instructions

### Method 1: Using the Automatic Start Script (Recommended)

1. **Clone this repository** to your Raspberry Pi:
   ```bash
   git clone https://github.com/yourusername/speechify.git
   cd speechify
   ```

2. **Run the start script** for a complete setup:
   ```bash
   chmod +x start.sh
   ./start.sh
   ```

   This script will:
   - Detect if you're running on a Raspberry Pi
   - Set up GPIO permissions if needed
   - Generate SSL certificates for HTTPS
   - Start LibreTranslate in Docker
   - Create a Python virtual environment
   - Install all required dependencies
   - Start the Speechify application

3. **Access the application** at:
   ```
   https://localhost:5000
   ```
   
   From other devices on your network:
   ```
   https://YOUR_PI_IP:5000
   ```
   
   Note: You will need to accept the security warning about the self-signed certificate.

### Method 2: Manual Installation

1. **Install system dependencies**:
   ```bash
   sudo apt-get update
   sudo apt-get install -y python3-venv python3-pip python3-gpiozero python3-rpi.gpio docker.io openssl
   ```

2. **Set up GPIO permissions** (for hardware buttons):
   ```bash
   sudo usermod -a -G gpio $USER
   sudo chmod 666 /dev/gpiomem
   ```

3. **Generate SSL certificates** for HTTPS (needed for microphone access):
   ```bash
   openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365 -subj "/CN=localhost"
   ```

4. **Set up LibreTranslate** for translations:
   ```bash
   sudo systemctl start docker
   docker run -d -p 5555:5000 libretranslate/libretranslate
   ```

5. **Create a Python virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r dependencies.txt
   ```

6. **Run the application**:
   ```bash
   python3 main.py
   ```

## Hardware Setup (Optional)

To use physical buttons and sensors with your Raspberry Pi:

1. **Connect buttons to GPIO pins**:
   - Source language button: GPIO 17
   - Target language button: GPIO 27
   - Microphone button: GPIO 22
   - Mode button: GPIO 23
   - PIR motion sensor: GPIO 4

   Connect each button with one terminal to the GPIO pin and the other terminal to GND.

2. **Customize GPIO pin assignments** (if needed):
   - Edit the constants in `services/hardware_control.py`:
     ```python
     DEFAULT_SOURCE_LANG_BTN_PIN = 17  # Change to your pin number
     DEFAULT_TARGET_LANG_BTN_PIN = 27  # Change to your pin number
     DEFAULT_MIC_BTN_PIN = 22         # Change to your pin number
     DEFAULT_MODE_BTN_PIN = 23        # Change to your pin number
     DEFAULT_PIR_SENSOR_PIN = 4       # Change to your pin number
     ```

## Usage Guide

### Web Interface

1. **Speech Recognition**:
   - Select your source language from the dropdown (English, Filipino, or Korean)
   - Click the microphone button and speak
   - Your speech will be converted to text

2. **Translation Mode**:
   - Select your source and target languages
   - Speak or type text in the input field
   - The translation will appear in the output field and be read aloud

3. **AI Assistant Mode**:
   - Switch to AI Assistant mode using the toggle button
   - Speak or type your question in the source language
   - The AI will respond in the same language

4. **Dark/Light Mode**:
   - Toggle between dark and light themes using the sun/moon icon

### Hardware Controls (If Connected)

1. **Source Language Button** (GPIO 17):
   - Press to cycle through source languages (English → Filipino → Korean → English)

2. **Target Language Button** (GPIO 27):
   - Press to cycle through target languages (English → Filipino → Korean → English)

3. **Microphone Button** (GPIO 22):
   - Press to start/stop recording

4. **Mode Button** (GPIO 23):
   - Press to switch between Translation and AI Assistant modes

5. **PIR Motion Sensor** (GPIO 4):
   - When motion is detected, the device will display a random greeting if it hasn't been used recently

## Running at Startup

To make Speechify start automatically when your Raspberry Pi boots:

1. **Create a systemd service file**:
   ```bash
   sudo nano /etc/systemd/system/speechify.service
   ```

2. **Add the following content**:
   ```
   [Unit]
   Description=Speechify Voice Translation System
   After=network.target docker.service

   [Service]
   Type=simple
   User=YOUR_USERNAME
   WorkingDirectory=/home/YOUR_USERNAME/speechify
   ExecStart=/home/YOUR_USERNAME/speechify/start.sh
   Restart=on-failure

   [Install]
   WantedBy=multi-user.target
   ```

3. **Enable the service**:
   ```bash
   sudo systemctl enable speechify.service
   ```

4. **Start the service**:
   ```bash
   sudo systemctl start speechify.service
   ```

## Complete Installation & Configuration Guide

### Prerequisites Installation

Before running the application, ensure your Raspberry Pi has all necessary components installed:

```bash
# Update your system
sudo apt-get update
sudo apt-get upgrade -y

# Install required system packages
sudo apt-get install -y \
    python3-pip \
    python3-venv \
    python3-dev \
    python3-gpiozero \
    python3-rpi.gpio \
    python3-pyaudio \
    portaudio19-dev \
    espeak \
    espeak-ng \
    libespeak-ng-dev \
    docker.io \
    openssl \
    alsa-utils \
    pulseaudio

# Enable services
sudo systemctl enable docker
sudo systemctl start docker

# Add user to necessary groups
sudo usermod -a -G gpio,audio,docker $USER

# Set proper permissions on GPIO memory interface
sudo chmod 666 /dev/gpiomem

# Test audio output
speaker-test -t wav -c 2

# Set audio volume to maximum
amixer set Master 100%
```

### Testing Audio Setup

Before proceeding, it's crucial to verify that audio input/output works correctly:

```bash
# Check audio devices
aplay -l    # Lists playback devices
arecord -l  # Lists recording devices

# Record a test audio clip (5 seconds)
arecord -d 5 -f cd test.wav

# Play it back
aplay test.wav

# If you don't hear anything, try changing the audio output
# Edit audio configuration
sudo nano /etc/asound.conf

# Add this content (replace card/device numbers based on your `aplay -l` output)
pcm.!default {
    type hw
    card 0  # Change this to your sound card number
}

ctl.!default {
    type hw
    card 0  # Change this to your sound card number
}
```

### Hardware Interface Setup

For physical buttons and motion sensors:

```bash
# Enable SPI and I2C interfaces if not already enabled
sudo raspi-config
# Navigate to "Interface Options" → Enable SPI, I2C

# Test GPIO functionality
gpio readall  # Shows all GPIO pin states

# Test button connection on GPIO 17
python3 -c "from gpiozero import Button; b = Button(17); print('Press the button...'); b.wait_for_press(); print('Button pressed!')"

# Test motion sensor on GPIO 4
python3 -c "from gpiozero import MotionSensor; m = MotionSensor(4); print('Waiting for motion...'); m.wait_for_motion(); print('Motion detected!')"
```

### Network Connectivity Test

```bash
# Test internet connectivity
ping -c 4 google.com

# Test local network
hostname -I  # Get your Pi's IP address
```

### Docker and LibreTranslate Setup

```bash
# Verify Docker is working
docker run hello-world

# Pull LibreTranslate image
docker pull libretranslate/libretranslate

# Test run LibreTranslate
docker run -d -p 5555:5000 --name libretranslate libretranslate/libretranslate

# Verify it's running
curl http://localhost:5555/languages
```

## Troubleshooting

### Speech Recognition Issues

If speech recognition isn't working properly:

1. **Check microphone**:
   ```bash
   # Make sure the right microphone is selected
   arecord -l
   
   # Test recording
   arecord -D plughw:0,0 -d 5 -f cd test.wav
   aplay test.wav
   ```

2. **Browser microphone access**:
   - Make sure you're using HTTPS (accept security warnings for self-signed certificate)
   - Open browser console (F12) to check for errors
   - Try in Chrome or Edge for best compatibility

3. **Fix microphone permission issues**:
   ```bash
   # Give access to audio devices
   sudo chmod 666 /dev/snd/*
   
   # Add user to audio group if not already
   sudo usermod -aG audio $USER
   ```

### Text-to-Speech Problems

If text-to-speech isn't working:

1. **Check audio output**:
   ```bash
   # Make sure audio output is working
   speaker-test -t wav -c 2
   
   # Check active sound cards
   cat /proc/asound/cards
   ```

2. **Install and test espeak**:
   ```bash
   # Install espeak if not already installed
   sudo apt-get install -y espeak espeak-ng
   
   # Test espeak
   espeak "This is a test"
   ```

3. **Test browser audio**:
   - Make sure browser volume is up
   - Try playing a test sound: `aplay /usr/share/sounds/alsa/Front_Center.wav`
   - Check browser console for autoplay policy violations

4. **If TTS still fails**:
   ```bash
   # Install additional TTS dependencies
   sudo apt-get install -y ffmpeg libttspico-utils
   pip install gTTS pyttsx3
   
   # Restart PulseAudio
   pulseaudio --kill
   pulseaudio --start
   ```

### Hardware Button Issues

If hardware buttons aren't working:

1. **Check GPIO permissions**:
   ```bash
   ls -l /dev/gpiomem
   ```
   It should show permissions like `crw-rw-rw-`

2. **Verify user permissions**:
   ```bash
   groups $USER
   ```
   You should see `gpio` in the list of groups

3. **Check connections**:
   - Make sure buttons are properly connected (one terminal to GPIO pin, other to GND)
   - Use a multimeter to test button continuity
   
4. **Test individual pins**:
   ```bash
   # Using gpiozero
   python3 -c "from gpiozero import Button; b = Button(17); print('Press button...'); b.wait_for_press(); print('Button works!')"
   
   # Using GPIO utility
   gpio -g read 17
   # Press button
   gpio -g read 17  # Should change from 1 to 0 when pressed
   ```

5. **Check GPIO mode**:
   - Our code uses BCM numbering, not physical pin numbering
   - Refer to `pinout` command to visualize GPIO pin mappings

### Motion Sensor Problems

If the PIR motion sensor isn't working:

1. **Check connections**:
   - VCC to 5V or 3.3V (check your sensor specs)
   - GND to ground
   - Signal/OUT to GPIO 4

2. **Adjust sensitivity**:
   - Many PIR sensors have sensitivity adjustment potentiometers
   - Gradually adjust it while testing

3. **Test the sensor directly**:
   ```bash
   python3 -c "from gpiozero import MotionSensor; import time; pir = MotionSensor(4); print('Waiting for motion...'); while True: if pir.motion_detected: print('Motion detected!'); time.sleep(0.5)"
   ```

4. **Warmup period**:
   - PIR sensors typically need a 1-2 minute warmup period
   - Wait after connecting power before testing

### LibreTranslate Issues

If translations aren't working:

1. **Check if LibreTranslate is running**:
   ```bash
   docker ps | grep libretranslate
   ```

2. **Test the LibreTranslate API**:
   ```bash
   curl http://localhost:5555/languages
   ```

3. **Check server logs**:
   ```bash
   docker logs $(docker ps -q --filter ancestor=libretranslate/libretranslate)
   ```

4. **Restart LibreTranslate**:
   ```bash
   docker restart $(docker ps -q --filter ancestor=libretranslate/libretranslate)
   ```

5. **If still not working**:
   ```bash
   # Remove existing container
   docker rm -f $(docker ps -q --filter ancestor=libretranslate/libretranslate)
   
   # Start new container with verbose logging
   docker run -d -p 5555:5000 --name libretranslate -e LT_DEBUG=true libretranslate/libretranslate
   ```

### Network/Internet Issues

If online features aren't working:

1. **Check internet connectivity**:
   ```bash
   ping -c 4 google.com
   ```

2. **Check local networking**:
   ```bash
   hostname -I  # Should return an IP address
   ```

3. **If using Wi-Fi**:
   ```bash
   # Check Wi-Fi connection
   iwconfig
   
   # Wi-Fi signal strength
   iwconfig wlan0 | grep -i --color quality
   ```

4. **DNS issues**:
   ```bash
   # Test DNS resolution
   nslookup google.com
   
   # If DNS fails, try setting Google DNS
   sudo nano /etc/dhcpcd.conf
   # Add these lines at the end
   # static domain_name_servers=8.8.8.8 8.8.4.4
   ```

### SSL/HTTPS Certificate Issues

If having issues with HTTPS:

1. **Regenerate certificates**:
   ```bash
   cd ~/speechify
   rm -f cert.pem key.pem
   openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365 -subj "/CN=localhost"
   ```

2. **Check certificate validity**:
   ```bash
   openssl x509 -in cert.pem -text -noout
   ```

3. **Ensure correct permissions**:
   ```bash
   chmod 644 cert.pem
   chmod 600 key.pem
   ```

### Application Not Starting

If the application refuses to start:

1. **Check for port conflicts**:
   ```bash
   sudo netstat -tulpn | grep 5000
   ```

2. **Check application logs**:
   ```bash
   # If using systemd
   sudo journalctl -u speechify.service -f
   
   # If running manually, check console output
   ```

3. **Verify Python virtual environment**:
   ```bash
   source venv/bin/activate
   pip list  # Verify all dependencies are installed
   ```

4. **Check file permissions**:
   ```bash
   # Make sure scripts are executable
   chmod +x start.sh setup.sh
   
   # Check owner of files
   ls -la
   ```

### RAM and CPU Usage Issues

If the application is sluggish or crashes:

1. **Monitor system resources**:
   ```bash
   top
   htop  # Install first: sudo apt install htop
   ```

2. **Check memory usage**:
   ```bash
   free -h
   ```

3. **Check temperature**:
   ```bash
   vcgencmd measure_temp
   ```

4. **Add swap space if needed**:
   ```bash
   # Check existing swap
   sudo swapon --show
   
   # Create 1GB swap file if needed
   sudo fallocate -l 1G /swapfile
   sudo chmod 600 /swapfile
   sudo mkswap /swapfile
   sudo swapon /swapfile
   
   # Make permanent
   echo '/swapfile swap swap defaults 0 0' | sudo tee -a /etc/fstab
   ```

## Customization

### Adding More Languages

To add support for additional languages:

1. Update the `SUPPORTED_LANGUAGES` dictionary in `config.py`
2. Add language mappings for Web Speech API in `static/js/app.js`
3. Add sample translations in `services/translation_service.py`
4. Add language-specific responses in `services/ai_assistant.py`

### Using Different LLM Models

To use a different AI model for the assistant:

1. Download a different GGUF model to the `models` directory
2. Update the `GGUF_MODEL_PATH` in `services/ai_assistant.py`

### Customizing Button Behavior

To change what the hardware buttons do:

1. Edit the handler methods in `services/hardware_control.py`:
   - `_handle_source_lang_button()`
   - `_handle_target_lang_button()`
   - `_handle_mic_button()`
   - `_handle_mode_button()`

## License

This project is licensed under the MIT License - see the LICENSE file for details.
