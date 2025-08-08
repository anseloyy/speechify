#!/usr/bin/env python3
"""
Raspberry Pi Performance Diagnostic Tool for Speechify
This script performs comprehensive performance tests and hardware checks
to ensure the Raspberry Pi is optimally configured for Speechify.
"""

import os
import sys
import time
import json
import shutil
import logging
import platform
import subprocess
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("pi-diagnostic")

# Constants
MIN_REQUIRED_MEMORY = 2048  # Minimum 2GB RAM required
MIN_TEMP_THRESHOLD = 30     # Minimum temperature (°C)
MAX_TEMP_THRESHOLD = 80     # Maximum temperature (°C)
MIN_CPU_SPEED = 1000        # Minimum CPU speed in MHz


class PiDiagnostic:
    """Raspberry Pi diagnostic utility for Speechify application"""
    
    def __init__(self):
        """Initialize the diagnostic tool"""
        self.results = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "system_info": {},
            "memory": {},
            "storage": {},
            "cpu": {},
            "temperature": {},
            "network": {},
            "audio": {},
            "gpio": {},
            "docker": {},
            "python": {},
            "dependencies": {}
        }
        
        self.is_raspberry_pi = self._check_if_raspberry_pi()
        
    def _check_if_raspberry_pi(self):
        """Check if running on a Raspberry Pi"""
        try:
            with open('/proc/cpuinfo', 'r') as f:
                cpuinfo = f.read()
            return 'Raspberry Pi' in cpuinfo or any(model in cpuinfo for model in ['BCM2708', 'BCM2709', 'BCM2710', 'BCM2835', 'BCM2836', 'BCM2837', 'BCM2711'])
        except Exception:
            return platform.machine().startswith('arm')
    
    def _run_command(self, command, shell=False):
        """Run shell command and return output"""
        try:
            if shell:
                process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            else:
                process = subprocess.Popen(command.split(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            stdout, stderr = process.communicate()
            return_code = process.returncode
            
            if return_code != 0:
                logger.warning(f"Command '{command}' returned non-zero code: {return_code}")
                logger.debug(f"stderr: {stderr}")
                
            return stdout.strip()
        except Exception as e:
            logger.error(f"Error running command '{command}': {str(e)}")
            return None
    
    def check_system_info(self):
        """Get basic system information"""
        logger.info("Checking system information...")
        
        # Get OS information
        os_info = self._run_command("cat /etc/os-release")
        os_info = dict(line.split('=', 1) for line in os_info.splitlines() if '=' in line)
        self.results["system_info"]["os"] = os_info.get('PRETTY_NAME', '').strip('"')
        
        # Get kernel version
        self.results["system_info"]["kernel"] = self._run_command("uname -r")
        
        # Get hostname
        self.results["system_info"]["hostname"] = self._run_command("hostname")
        
        # Get uptime
        uptime_seconds = float(self._run_command("cat /proc/uptime").split()[0])
        days, remainder = divmod(uptime_seconds, 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, seconds = divmod(remainder, 60)
        self.results["system_info"]["uptime"] = f"{int(days)}d {int(hours)}h {int(minutes)}m {int(seconds)}s"
        
        # Get Raspberry Pi model
        if self.is_raspberry_pi:
            model = self._run_command("cat /proc/device-tree/model", shell=True).strip('\0')
            self.results["system_info"]["model"] = model
        else:
            self.results["system_info"]["model"] = "Not a Raspberry Pi"
        
        return self.results["system_info"]
        
    def check_memory(self):
        """Check memory (RAM) status"""
        logger.info("Checking memory status...")
        
        mem_info = {}
        with open('/proc/meminfo', 'r') as f:
            for line in f:
                if ':' in line:
                    key, value = line.split(':', 1)
                    mem_info[key.strip()] = value.strip()
        
        # Calculate memory values in MB
        total_kb = int(mem_info.get('MemTotal', '0').split()[0])
        free_kb = int(mem_info.get('MemFree', '0').split()[0])
        available_kb = int(mem_info.get('MemAvailable', '0').split()[0])
        
        total_mb = total_kb // 1024
        free_mb = free_kb // 1024
        available_mb = available_kb // 1024
        used_mb = total_mb - free_mb
        
        self.results["memory"]["total_mb"] = total_mb
        self.results["memory"]["used_mb"] = used_mb
        self.results["memory"]["free_mb"] = free_mb
        self.results["memory"]["available_mb"] = available_mb
        self.results["memory"]["usage_percent"] = round((used_mb / total_mb) * 100, 1)
        
        # Check swap
        total_swap_kb = int(mem_info.get('SwapTotal', '0').split()[0])
        free_swap_kb = int(mem_info.get('SwapFree', '0').split()[0])
        
        total_swap_mb = total_swap_kb // 1024
        free_swap_mb = free_swap_kb // 1024
        used_swap_mb = total_swap_mb - free_swap_mb
        
        self.results["memory"]["swap_total_mb"] = total_swap_mb
        self.results["memory"]["swap_used_mb"] = used_swap_mb
        self.results["memory"]["swap_free_mb"] = free_swap_mb
        
        if total_swap_mb > 0:
            self.results["memory"]["swap_usage_percent"] = round((used_swap_mb / total_swap_mb) * 100, 1)
        else:
            self.results["memory"]["swap_usage_percent"] = 0
        
        # Set status
        if total_mb < MIN_REQUIRED_MEMORY:
            self.results["memory"]["status"] = "WARNING"
            self.results["memory"]["recommendation"] = f"Insufficient RAM for optimal performance. Recommended: ≥{MIN_REQUIRED_MEMORY}MB"
        else:
            self.results["memory"]["status"] = "OK"
            self.results["memory"]["recommendation"] = "RAM is sufficient"
        
        return self.results["memory"]
    
    def check_storage(self):
        """Check storage status"""
        logger.info("Checking storage status...")
        
        # Get filesystem usage
        df_output = self._run_command("df -h /")
        lines = df_output.splitlines()
        if len(lines) >= 2:
            parts = lines[1].split()
            if len(parts) >= 6:
                self.results["storage"]["filesystem"] = parts[0]
                self.results["storage"]["size"] = parts[1]
                self.results["storage"]["used"] = parts[2]
                self.results["storage"]["available"] = parts[3]
                self.results["storage"]["usage_percent"] = parts[4].rstrip('%')
                self.results["storage"]["mount_point"] = parts[5]
        
        # Check if storage is sufficient (at least 1GB free)
        if 'available' in self.results["storage"]:
            available = self.results["storage"]["available"]
            unit = available[-1]
            value = float(available[:-1])
            
            # Convert to GB for easier comparison
            if unit == 'T':
                available_gb = value * 1024
            elif unit == 'G':
                available_gb = value
            elif unit == 'M':
                available_gb = value / 1024
            else:
                available_gb = 0
            
            self.results["storage"]["available_gb"] = round(available_gb, 2)
            
            if available_gb < 1:
                self.results["storage"]["status"] = "WARNING"
                self.results["storage"]["recommendation"] = "Less than 1GB free space. Cleanup recommended."
            else:
                self.results["storage"]["status"] = "OK"
                self.results["storage"]["recommendation"] = "Storage space is sufficient"
        
        # Check SD card speed (if on Raspberry Pi)
        if self.is_raspberry_pi:
            try:
                # Create a temporary 10MB file
                logger.info("Testing storage speed...")
                temp_file = "/tmp/speedtest.dat"
                self._run_command(f"dd if=/dev/zero of={temp_file} bs=1M count=10 conv=fsync", shell=True)
                
                # Measure write speed
                write_output = self._run_command(f"dd if=/dev/zero of={temp_file} bs=1M count=100 conv=fsync", shell=True)
                for line in write_output.splitlines():
                    if "bytes/sec" in line or "B/s" in line:
                        self.results["storage"]["write_speed"] = line.strip()
                
                # Measure read speed
                read_output = self._run_command(f"dd if={temp_file} of=/dev/null bs=1M count=100", shell=True)
                for line in read_output.splitlines():
                    if "bytes/sec" in line or "B/s" in line:
                        self.results["storage"]["read_speed"] = line.strip()
                
                # Clean up
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except Exception as e:
                logger.error(f"Error testing storage speed: {str(e)}")
        
        return self.results["storage"]
    
    def check_cpu(self):
        """Check CPU information and performance"""
        logger.info("Checking CPU information...")
        
        # Get CPU information
        cpu_info = {}
        with open('/proc/cpuinfo', 'r') as f:
            for line in f:
                if ':' in line:
                    key, value = line.split(':', 1)
                    cpu_info[key.strip()] = value.strip()
        
        # Extract relevant information
        self.results["cpu"]["model"] = cpu_info.get('model name', cpu_info.get('Model', 'Unknown'))
        self.results["cpu"]["cores"] = self._run_command("nproc")
        
        # Get CPU frequency (current, min, max)
        if os.path.exists('/sys/devices/system/cpu/cpu0/cpufreq/'):
            try:
                with open('/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq', 'r') as f:
                    self.results["cpu"]["current_freq_mhz"] = int(f.read().strip()) // 1000
                with open('/sys/devices/system/cpu/cpu0/cpufreq/scaling_min_freq', 'r') as f:
                    self.results["cpu"]["min_freq_mhz"] = int(f.read().strip()) // 1000
                with open('/sys/devices/system/cpu/cpu0/cpufreq/scaling_max_freq', 'r') as f:
                    self.results["cpu"]["max_freq_mhz"] = int(f.read().strip()) // 1000
                with open('/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor', 'r') as f:
                    self.results["cpu"]["governor"] = f.read().strip()
            except Exception as e:
                logger.error(f"Error reading CPU frequency: {str(e)}")
        
        # Get CPU load
        loadavg = os.getloadavg()
        self.results["cpu"]["load_1min"] = loadavg[0]
        self.results["cpu"]["load_5min"] = loadavg[1]
        self.results["cpu"]["load_15min"] = loadavg[2]
        
        # Check for throttling (only on Raspberry Pi)
        if self.is_raspberry_pi:
            try:
                throttled_output = self._run_command("vcgencmd get_throttled")
                throttled_value = int(throttled_output.split('=')[1], 16)
                
                self.results["cpu"]["throttled"] = {
                    "raw_value": hex(throttled_value),
                    "under_voltage_now": bool(throttled_value & 0x1),
                    "freq_capped_now": bool(throttled_value & 0x2),
                    "throttled_now": bool(throttled_value & 0x4),
                    "under_voltage_occurred": bool(throttled_value & 0x10000),
                    "freq_capped_occurred": bool(throttled_value & 0x20000),
                    "throttled_occurred": bool(throttled_value & 0x40000)
                }
                
                # Check if any throttling issues
                any_throttling = any([
                    self.results["cpu"]["throttled"]["under_voltage_now"],
                    self.results["cpu"]["throttled"]["freq_capped_now"],
                    self.results["cpu"]["throttled"]["throttled_now"]
                ])
                
                if any_throttling:
                    self.results["cpu"]["status"] = "WARNING"
                    self.results["cpu"]["recommendation"] = "CPU is being throttled. Check power supply and cooling."
                else:
                    self.results["cpu"]["status"] = "OK"
                    self.results["cpu"]["recommendation"] = "CPU is running optimally"
                    
            except Exception as e:
                logger.error(f"Error checking throttling: {str(e)}")
        
        # Check if CPU is sufficient
        if "current_freq_mhz" in self.results["cpu"]:
            if self.results["cpu"]["current_freq_mhz"] < MIN_CPU_SPEED:
                if "status" not in self.results["cpu"] or self.results["cpu"]["status"] == "OK":
                    self.results["cpu"]["status"] = "WARNING"
                    self.results["cpu"]["recommendation"] = f"CPU frequency is low. Recommended: ≥{MIN_CPU_SPEED}MHz"
            elif "status" not in self.results["cpu"]:
                self.results["cpu"]["status"] = "OK"
                self.results["cpu"]["recommendation"] = "CPU speed is sufficient"
                
        return self.results["cpu"]
    
    def check_temperature(self):
        """Check system temperature"""
        logger.info("Checking system temperature...")
        
        if self.is_raspberry_pi:
            try:
                temp_output = self._run_command("vcgencmd measure_temp")
                temp_value = float(temp_output.replace("temp=", "").replace("'C", ""))
                self.results["temperature"]["cpu_temp_c"] = temp_value
                
                if temp_value > MAX_TEMP_THRESHOLD:
                    self.results["temperature"]["status"] = "WARNING"
                    self.results["temperature"]["recommendation"] = f"CPU temperature is too high (>{MAX_TEMP_THRESHOLD}°C). Improve cooling."
                elif temp_value < MIN_TEMP_THRESHOLD:
                    self.results["temperature"]["status"] = "OK"
                    self.results["temperature"]["recommendation"] = f"CPU temperature is very low (<{MIN_TEMP_THRESHOLD}°C). No issues."
                else:
                    self.results["temperature"]["status"] = "OK"
                    self.results["temperature"]["recommendation"] = "CPU temperature is within normal range"
            except Exception as e:
                logger.error(f"Error checking temperature: {str(e)}")
        else:
            self.results["temperature"]["status"] = "UNKNOWN"
            self.results["temperature"]["recommendation"] = "Temperature monitoring not available on this device"
        
        return self.results["temperature"]
        
    def check_network(self):
        """Check network connectivity"""
        logger.info("Checking network connectivity...")
        
        # Check network interfaces
        ip_output = self._run_command("ip -o addr show scope global")
        interfaces = []
        
        for line in ip_output.splitlines():
            parts = line.strip().split()
            if len(parts) >= 4:
                interface = {
                    "name": parts[1],
                    "type": "wireless" if parts[1].startswith("wl") else "wired",
                    "address": parts[3]
                }
                interfaces.append(interface)
        
        self.results["network"]["interfaces"] = interfaces
        
        # Check DNS resolution
        dns_test = self._run_command("ping -c 1 -W 2 google.com")
        self.results["network"]["dns_working"] = "time=" in dns_test
        
        # Check internet connectivity with multiple sources
        internet_checks = []
        for domain in ["google.com", "cloudflare.com", "example.com"]:
            ping_test = self._run_command(f"ping -c 1 -W 2 {domain}")
            result = {
                "domain": domain,
                "reachable": "time=" in ping_test
            }
            if "time=" in ping_test:
                time_parts = ping_test.split("time=")[1].split()[0]
                result["latency_ms"] = time_parts
            internet_checks.append(result)
        
        self.results["network"]["internet_checks"] = internet_checks
        self.results["network"]["internet_working"] = any(check["reachable"] for check in internet_checks)
        
        # Check if LibreTranslate API is accessible (usually on port 5555)
        libre_test = self._run_command("curl -s -o /dev/null -w '%{http_code}' http://localhost:5555/languages")
        self.results["network"]["libretranslate_accessible"] = libre_test == "200"
        
        # Overall network status
        if not self.results["network"]["internet_working"]:
            self.results["network"]["status"] = "WARNING"
            self.results["network"]["recommendation"] = "No internet connectivity. Check network settings or Wi-Fi connection."
        elif not self.results["network"]["dns_working"]:
            self.results["network"]["status"] = "WARNING"
            self.results["network"]["recommendation"] = "DNS resolution not working. Check DNS settings."
        elif not self.results["network"]["libretranslate_accessible"]:
            self.results["network"]["status"] = "WARNING"
            self.results["network"]["recommendation"] = "LibreTranslate API not accessible. Check Docker container."
        else:
            self.results["network"]["status"] = "OK"
            self.results["network"]["recommendation"] = "Network connectivity is good"
        
        return self.results["network"]
    
    def check_audio(self):
        """Check audio devices"""
        logger.info("Checking audio devices...")
        
        # Check audio playback devices
        aplay_output = self._run_command("aplay -l")
        self.results["audio"]["playback_devices"] = aplay_output
        
        # Check audio recording devices
        arecord_output = self._run_command("arecord -l")
        self.results["audio"]["recording_devices"] = arecord_output
        
        # Check if audio devices are available
        has_playback = "card" in aplay_output.lower()
        has_recording = "card" in arecord_output.lower()
        
        self.results["audio"]["has_playback_device"] = has_playback
        self.results["audio"]["has_recording_device"] = has_recording
        
        # Check for PulseAudio
        pulseaudio_check = self._run_command("ps -e | grep pulseaudio")
        self.results["audio"]["pulseaudio_running"] = bool(pulseaudio_check)
        
        # Check audio permissions
        user = self._run_command("whoami")
        groups_output = self._run_command(f"groups {user}")
        self.results["audio"]["user_in_audio_group"] = "audio" in groups_output
        
        # Overall audio status
        if not has_playback:
            self.results["audio"]["status"] = "WARNING"
            self.results["audio"]["recommendation"] = "No audio playback device detected. Check audio hardware."
        elif not has_recording:
            self.results["audio"]["status"] = "WARNING"
            self.results["audio"]["recommendation"] = "No audio recording device detected. Check microphone."
        elif not self.results["audio"]["user_in_audio_group"]:
            self.results["audio"]["status"] = "WARNING"
            self.results["audio"]["recommendation"] = "User not in 'audio' group. Run: sudo usermod -a -G audio $USER"
        else:
            self.results["audio"]["status"] = "OK"
            self.results["audio"]["recommendation"] = "Audio devices are properly configured"
        
        return self.results["audio"]
    
    def check_gpio(self):
        """Check GPIO status"""
        logger.info("Checking GPIO configuration...")
        
        if not self.is_raspberry_pi:
            self.results["gpio"]["status"] = "UNKNOWN"
            self.results["gpio"]["recommendation"] = "GPIO only available on Raspberry Pi"
            return self.results["gpio"]
        
        # Check if /dev/gpiomem exists and is accessible
        gpiomem_exists = os.path.exists("/dev/gpiomem")
        self.results["gpio"]["gpiomem_exists"] = gpiomem_exists
        
        if gpiomem_exists:
            gpiomem_permissions = self._run_command("ls -l /dev/gpiomem")
            self.results["gpio"]["gpiomem_permissions"] = gpiomem_permissions
            
            # Check if it's world readable/writable
            self.results["gpio"]["gpiomem_accessible"] = "crw-rw-rw-" in gpiomem_permissions
        else:
            self.results["gpio"]["gpiomem_accessible"] = False
        
        # Check if user is in gpio group
        user = self._run_command("whoami")
        groups_output = self._run_command(f"groups {user}")
        self.results["gpio"]["user_in_gpio_group"] = "gpio" in groups_output
        
        # Check if GPIO Python modules are installed
        try:
            import importlib.util
            gpiozero_spec = importlib.util.find_spec("gpiozero")
            self.results["gpio"]["gpiozero_installed"] = gpiozero_spec is not None
        except ImportError:
            self.results["gpio"]["gpiozero_installed"] = False
        
        # Check RPi.GPIO
        try:
            import importlib.util
            rpigpio_spec = importlib.util.find_spec("RPi.GPIO")
            self.results["gpio"]["rpigpio_installed"] = rpigpio_spec is not None
        except ImportError:
            self.results["gpio"]["rpigpio_installed"] = False
        
        # Overall GPIO status
        if not gpiomem_exists:
            self.results["gpio"]["status"] = "WARNING"
            self.results["gpio"]["recommendation"] = "GPIO memory interface not found. Check if SPI is enabled in raspi-config."
        elif not self.results["gpio"]["gpiomem_accessible"]:
            self.results["gpio"]["status"] = "WARNING"
            self.results["gpio"]["recommendation"] = "GPIO memory interface not accessible. Run: sudo chmod 666 /dev/gpiomem"
        elif not self.results["gpio"]["user_in_gpio_group"]:
            self.results["gpio"]["status"] = "WARNING"
            self.results["gpio"]["recommendation"] = "User not in 'gpio' group. Run: sudo usermod -a -G gpio $USER"
        elif not self.results["gpio"]["gpiozero_installed"] or not self.results["gpio"]["rpigpio_installed"]:
            self.results["gpio"]["status"] = "WARNING"
            self.results["gpio"]["recommendation"] = "GPIO Python modules missing. Run: sudo apt-get install python3-gpiozero python3-rpi.gpio"
        else:
            self.results["gpio"]["status"] = "OK"
            self.results["gpio"]["recommendation"] = "GPIO is properly configured"
        
        return self.results["gpio"]
    
    def check_docker(self):
        """Check Docker status"""
        logger.info("Checking Docker configuration...")
        
        # Check if Docker is installed
        docker_version = self._run_command("docker --version")
        self.results["docker"]["installed"] = "Docker version" in docker_version
        
        if not self.results["docker"]["installed"]:
            self.results["docker"]["status"] = "WARNING"
            self.results["docker"]["recommendation"] = "Docker not installed. Run: sudo apt-get install -y docker.io"
            return self.results["docker"]
        
        self.results["docker"]["version"] = docker_version
        
        # Check if Docker service is running
        docker_ps = self._run_command("docker ps")
        self.results["docker"]["service_running"] = "CONTAINER ID" in docker_ps
        
        # Check if user can run Docker without sudo
        user = self._run_command("whoami")
        groups_output = self._run_command(f"groups {user}")
        self.results["docker"]["user_in_docker_group"] = "docker" in groups_output
        
        # Check if LibreTranslate container is running
        libre_container = self._run_command("docker ps | grep libretranslate")
        self.results["docker"]["libretranslate_running"] = bool(libre_container)
        
        if self.results["docker"]["libretranslate_running"]:
            # Get container details
            container_id = libre_container.split()[0]
            container_info = self._run_command(f"docker inspect {container_id}")
            
            try:
                container_json = json.loads(container_info)
                if container_json and len(container_json) > 0:
                    port_bindings = container_json[0].get("HostConfig", {}).get("PortBindings", {})
                    self.results["docker"]["libretranslate_port"] = list(port_bindings.keys())[0].split('/')[0] if port_bindings else "unknown"
            except Exception as e:
                logger.error(f"Error parsing Docker container info: {str(e)}")
        
        # Overall Docker status
        if not self.results["docker"]["service_running"]:
            self.results["docker"]["status"] = "WARNING"
            self.results["docker"]["recommendation"] = "Docker service not running. Run: sudo systemctl start docker"
        elif not self.results["docker"]["user_in_docker_group"]:
            self.results["docker"]["status"] = "WARNING"
            self.results["docker"]["recommendation"] = "User not in 'docker' group. Run: sudo usermod -aG docker $USER"
        elif not self.results["docker"]["libretranslate_running"]:
            self.results["docker"]["status"] = "WARNING"
            self.results["docker"]["recommendation"] = "LibreTranslate container not running. Run: docker run -d -p 5555:5000 libretranslate/libretranslate"
        else:
            self.results["docker"]["status"] = "OK"
            self.results["docker"]["recommendation"] = "Docker is properly configured"
        
        return self.results["docker"]
    
    def check_python(self):
        """Check Python configuration"""
        logger.info("Checking Python configuration...")
        
        # Check Python version
        python_version = self._run_command("python3 --version")
        self.results["python"]["version"] = python_version
        
        # Check if Python version is sufficient (3.7+)
        version_sufficient = False
        if "Python 3." in python_version:
            minor_version = int(python_version.split('.')[1])
            version_sufficient = minor_version >= 7
        
        self.results["python"]["version_sufficient"] = version_sufficient
        
        # Check for virtual environment
        venv_path = os.path.join(os.getcwd(), "venv")
        self.results["python"]["venv_exists"] = os.path.isdir(venv_path)
        
        # Check pip
        pip_version = self._run_command("pip3 --version")
        self.results["python"]["pip_installed"] = "pip" in pip_version
        
        if self.results["python"]["pip_installed"]:
            self.results["python"]["pip_version"] = pip_version
        
        # Overall Python status
        if not version_sufficient:
            self.results["python"]["status"] = "WARNING"
            self.results["python"]["recommendation"] = "Python version should be 3.7 or higher"
        elif not self.results["python"]["pip_installed"]:
            self.results["python"]["status"] = "WARNING"
            self.results["python"]["recommendation"] = "pip not installed. Run: sudo apt-get install python3-pip"
        elif not self.results["python"]["venv_exists"]:
            self.results["python"]["status"] = "WARNING"
            self.results["python"]["recommendation"] = "Virtual environment not found. Run: python3 -m venv venv"
        else:
            self.results["python"]["status"] = "OK"
            self.results["python"]["recommendation"] = "Python is properly configured"
        
        return self.results["python"]
    
    def check_dependencies(self):
        """Check required dependencies"""
        logger.info("Checking required dependencies...")
        
        dependencies = [
            "flask",
            "gunicorn",
            "flask-sqlalchemy",
            "psycopg2-binary",
            "requests",
        ]
        
        optional_dependencies = [
            "google-cloud-speech",
            "google-cloud-translate",
            "pyttsx3",
            "sounddevice",
            "llama-cpp-python",
        ]
        
        # Check required dependencies
        installed_deps = {}
        for dep in dependencies:
            try:
                import importlib.util
                spec = importlib.util.find_spec(dep.replace('-', '_'))
                installed_deps[dep] = spec is not None
            except ImportError:
                installed_deps[dep] = False
        
        self.results["dependencies"]["required"] = installed_deps
        self.results["dependencies"]["all_required_installed"] = all(installed_deps.values())
        
        # Check optional dependencies
        optional_deps = {}
        for dep in optional_dependencies:
            try:
                import importlib.util
                spec = importlib.util.find_spec(dep.replace('-', '_'))
                optional_deps[dep] = spec is not None
            except ImportError:
                optional_deps[dep] = False
        
        self.results["dependencies"]["optional"] = optional_deps
        
        # Check for dependencies.txt file
        deps_file = os.path.join(os.getcwd(), "dependencies.txt")
        self.results["dependencies"]["dependencies_file_exists"] = os.path.isfile(deps_file)
        
        # Overall dependencies status
        if not self.results["dependencies"]["all_required_installed"]:
            missing_deps = [dep for dep, installed in installed_deps.items() if not installed]
            self.results["dependencies"]["status"] = "WARNING"
            self.results["dependencies"]["recommendation"] = f"Missing required dependencies: {', '.join(missing_deps)}. Run: pip install -r dependencies.txt"
        elif not self.results["dependencies"]["dependencies_file_exists"]:
            self.results["dependencies"]["status"] = "WARNING"
            self.results["dependencies"]["recommendation"] = "dependencies.txt file not found. This might cause issues with installation."
        else:
            self.results["dependencies"]["status"] = "OK"
            self.results["dependencies"]["recommendation"] = "All required dependencies are installed"
        
        return self.results["dependencies"]
    
    def run_all_checks(self):
        """Run all diagnostic checks"""
        logger.info("Starting comprehensive Raspberry Pi diagnostic...")
        
        start_time = time.time()
        
        # Run all checks
        self.check_system_info()
        self.check_memory()
        self.check_storage()
        self.check_cpu()
        self.check_temperature()
        self.check_network()
        self.check_audio()
        self.check_gpio()
        self.check_docker()
        self.check_python()
        self.check_dependencies()
        
        # Add time taken
        self.results["time_taken_seconds"] = round(time.time() - start_time, 2)
        
        # Generate overall status
        self._generate_overall_status()
        
        return self.results
    
    def _generate_overall_status(self):
        """Generate overall status based on all checks"""
        status_counts = {"OK": 0, "WARNING": 0, "ERROR": 0, "UNKNOWN": 0}
        
        # Count statuses from all sections
        for section_name, section_data in self.results.items():
            if isinstance(section_data, dict) and "status" in section_data:
                status = section_data["status"]
                status_counts[status] = status_counts.get(status, 0) + 1
        
        # Generate summary
        self.results["summary"] = {
            "status_counts": status_counts,
            "total_checks": sum(status_counts.values())
        }
        
        # Set overall status
        if status_counts.get("ERROR", 0) > 0:
            self.results["summary"]["overall_status"] = "ERROR"
            self.results["summary"]["overall_message"] = "System has critical issues that need to be resolved"
        elif status_counts.get("WARNING", 0) > 0:
            self.results["summary"]["overall_status"] = "WARNING"
            self.results["summary"]["overall_message"] = "System has some warnings that should be addressed"
        else:
            self.results["summary"]["overall_status"] = "OK"
            self.results["summary"]["overall_message"] = "System is properly configured for Speechify"
        
        return self.results["summary"]
    
    def save_results(self, filename=None):
        """Save results to a JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"pi_diagnostic_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        logger.info(f"Results saved to {filename}")
        return filename
    
    def print_summary(self):
        """Print a summary of the diagnostic results"""
        if "summary" not in self.results:
            self._generate_overall_status()
        
        summary = self.results["summary"]
        overall_status = summary["overall_status"]
        
        color_codes = {
            "OK": "\033[92m",  # Green
            "WARNING": "\033[93m",  # Yellow
            "ERROR": "\033[91m",  # Red
            "RESET": "\033[0m",  # Reset
        }
        
        print("\n" + "=" * 80)
        print(f"{color_codes[overall_status]}RASPBERRY PI DIAGNOSTIC SUMMARY{color_codes['RESET']}")
        print("=" * 80)
        
        print(f"\nOVERALL STATUS: {color_codes[overall_status]}{overall_status}{color_codes['RESET']}")
        print(f"MESSAGE: {summary['overall_message']}")
        print(f"TIME TAKEN: {self.results['time_taken_seconds']} seconds")
        print("\n" + "-" * 80)
        
        # Print section statuses
        print("\nSECTION STATUSES:")
        for section_name, section_data in self.results.items():
            if isinstance(section_data, dict) and "status" in section_data:
                status = section_data["status"]
                recommendation = section_data.get("recommendation", "")
                
                status_color = color_codes.get(status, "")
                print(f"  - {section_name.upper()}: {status_color}{status}{color_codes['RESET']}")
                if recommendation:
                    print(f"      {recommendation}")
        
        print("\n" + "-" * 80)
        print("For detailed results, check the saved JSON file.")
        print("=" * 80 + "\n")


def main():
    """Main function to run the diagnostic tool"""
    # Parse command-line arguments
    import argparse
    parser = argparse.ArgumentParser(description='Raspberry Pi Performance Diagnostic Tool for Speechify')
    parser.add_argument('--json', '-j', help='Save results to specified JSON file')
    parser.add_argument('--quiet', '-q', action='store_true', help='Run in quiet mode (less output)')
    args = parser.parse_args()
    
    # Set logging level based on quiet mode
    if args.quiet:
        logging.getLogger("pi-diagnostic").setLevel(logging.WARNING)
    
    # Run diagnostics
    diagnostic = PiDiagnostic()
    diagnostic.run_all_checks()
    
    # Save results
    json_file = diagnostic.save_results(args.json)
    
    # Print summary
    diagnostic.print_summary()
    
    # Return exit code based on overall status
    if diagnostic.results["summary"]["overall_status"] == "ERROR":
        return 2
    elif diagnostic.results["summary"]["overall_status"] == "WARNING":
        return 1
    else:
        return 0


if __name__ == "__main__":
    sys.exit(main())