"""
Hardware control service for Raspberry Pi physical buttons and sensors.
Uses file-based communication as a reliable fallback.
"""

import logging
import random
import threading
import time
import json
import os
from datetime import datetime, timedelta
from functools import partial

# Conditional import for gpiozero
import platform

# Check if we're on a Raspberry Pi
IS_RASPBERRY_PI = platform.machine().startswith('arm') or os.environ.get('PI_MODE', '').lower() in ('true', '1', 't')

# Try to import gpiozero
try:
    from gpiozero import Button, MotionSensor
    GPIO_AVAILABLE = True
    logging.info("GPIO modules successfully imported")
except (ImportError, ModuleNotFoundError):
    GPIO_AVAILABLE = False
    if IS_RASPBERRY_PI:
        logging.error("GPIO modules not available on Raspberry Pi. This is a critical error!")
        logging.error("Try: sudo apt-get update && sudo apt-get install -y python3-gpiozero rpi.gpio")
        logging.error("Also check: sudo usermod -a -G gpio $USER && sudo chmod 666 /dev/gpiomem")
    else:
        logging.warning("GPIO modules not available. Hardware buttons will be disabled.")
    
    # Create mock classes for development environments
    class Button:
        def __init__(self, pin, bounce_time=None):
            self.pin = pin
            self.bounce_time = bounce_time
            self._when_pressed = None
            
        @property
        def when_pressed(self):
            return self._when_pressed
            
        @when_pressed.setter
        def when_pressed(self, func):
            self._when_pressed = func
            # For testing/debug in non-Pi environments
            logging.debug(f"Button on pin {self.pin} would trigger {func.__name__} if pressed")
        
    class MotionSensor:
        def __init__(self, pin):
            self.pin = pin
            self._when_motion = None
            
        @property
        def when_motion(self):
            return self._when_motion
            
        @when_motion.setter
        def when_motion(self, func):
            self._when_motion = func
            # For testing/debug in non-Pi environments
            logging.debug(f"Motion sensor on pin {self.pin} would trigger {func.__name__} if activated")

# Configure logging
logger = logging.getLogger(__name__)

# Default GPIO pin assignments (BCM numbering)
DEFAULT_SOURCE_LANG_BTN_PIN = 17  # GPIO17
DEFAULT_TARGET_LANG_BTN_PIN = 27  # GPIO27
DEFAULT_MIC_BTN_PIN = 22         # GPIO22
DEFAULT_MODE_BTN_PIN = 23        # GPIO23
DEFAULT_PIR_SENSOR_PIN = 5       # GPIO

# Constants
DEBOUNCE_TIME = 0.3              # Button debounce time in seconds
ACTION_FILE = "hardware_actions.json"  # File for communication with main app
GREETINGS = {
    'en': [
        "Hello! How can I help you today?",
        "Welcome! Feel free to ask me anything.",
        "Hi there! Ready to translate for you."
    ],
    'tl': [
        "Kumusta! Paano kita matutulungan ngayon?",
        "Maligayang pagdating! Huwag mag-atubiling magtanong.",
        "Kamusta! Handa na akong magsalin para sa iyo."
    ],
    'ko': [
        "안녕하세요! 오늘 어떻게 도와 드릴까요?",
        "환영합니다! 언제든지 물어보세요.",
        "안녕! 번역할 준비가 되었습니다."
    ]
}


class HardwareControl:
    def __init__(self):
        """
        Initialize hardware control with button handlers and PIR sensor.
        Uses file-based communication for reliability.
        """
        self.is_active = False
        self.last_interaction = datetime.now()
        self.interaction_cooldown = 5  # seconds
        self.last_motion_time = datetime.now() - timedelta(minutes=1)
        self.motion_cooldown = 30  # seconds
        self.is_in_use = False
        
        # Track when the device was last used
        self.last_usage_time = datetime.now() - timedelta(minutes=10)  # Initialize to 10 minutes ago
        # Setting the idle threshold - device is considered "not in use" after this many seconds
        self.idle_threshold = 60  # Consider idle after 60 seconds of no interaction
        
        # Keep track if someone is using the device
        self.usage_check_thread = None
        
        # Hardware components
        self.source_lang_button = None
        self.target_lang_button = None
        self.mic_button = None
        self.mode_button = None
        self.pir_sensor = None
        
        # Create action file if it doesn't exist
        if not os.path.exists(ACTION_FILE):
            with open(ACTION_FILE, 'w') as f:
                json.dump([], f)
        
        # Only initialize hardware if GPIO is available
        if GPIO_AVAILABLE:
            self._init_hardware()
            self.is_active = True
            # Start checking for device usage
            self.usage_check_thread = threading.Thread(target=self._check_usage_loop, daemon=True)
            self.usage_check_thread.start()
            logger.info("Hardware controls initialized successfully")
        else:
            logger.warning("Hardware controls not available - GPIO missing")
    
    def _init_hardware(self):
        """Initialize all hardware components with appropriate handlers"""
        try:
            # Button for cycling source language (en -> tl -> ko -> en)
            self.source_lang_button = Button(
                DEFAULT_SOURCE_LANG_BTN_PIN, 
                bounce_time=DEBOUNCE_TIME
            )
            self.source_lang_button.when_pressed = self._handle_source_lang_button
            logger.info(f"Source language button initialized on pin {DEFAULT_SOURCE_LANG_BTN_PIN}")
        except Exception as e:
            logger.error(f"Failed to initialize source language button: {e}")
            self.source_lang_button = None
        
        try:
            # Button for cycling target language (en -> tl -> ko -> en)
            self.target_lang_button = Button(
                DEFAULT_TARGET_LANG_BTN_PIN, 
                bounce_time=DEBOUNCE_TIME
            )
            self.target_lang_button.when_pressed = self._handle_target_lang_button
            logger.info(f"Target language button initialized on pin {DEFAULT_TARGET_LANG_BTN_PIN}")
        except Exception as e:
            logger.error(f"Failed to initialize target language button: {e}")
            self.target_lang_button = None
        
        try:
            # Button for toggling microphone on/off
            self.mic_button = Button(
                DEFAULT_MIC_BTN_PIN, 
                bounce_time=DEBOUNCE_TIME
            )
            self.mic_button.when_pressed = self._handle_mic_button
            logger.info(f"Microphone button initialized on pin {DEFAULT_MIC_BTN_PIN}")
        except Exception as e:
            logger.error(f"Failed to initialize microphone button: {e}")
            self.mic_button = None
        
        try:
            # Button for switching between translation/assistant mode
            self.mode_button = Button(
                DEFAULT_MODE_BTN_PIN, 
                bounce_time=DEBOUNCE_TIME
            )
            self.mode_button.when_pressed = self._handle_mode_button
            logger.info(f"Mode button initialized on pin {DEFAULT_MODE_BTN_PIN}")
        except Exception as e:
            logger.error(f"Failed to initialize mode button: {e}")
            self.mode_button = None
        
        try:
            # PIR motion sensor for automatic greetings
            self.pir_sensor = MotionSensor(DEFAULT_PIR_SENSOR_PIN)
            self.pir_sensor.when_motion = self._handle_motion_detected
            logger.info(f"PIR motion sensor initialized on pin {DEFAULT_PIR_SENSOR_PIN}")
        except Exception as e:
            logger.error(f"Failed to initialize PIR sensor: {e}")
            self.pir_sensor = None
        
        # Check if at least basic buttons were initialized
        if all(btn is None for btn in [self.source_lang_button, self.target_lang_button, 
                                     self.mic_button, self.mode_button]):
            logger.error("All hardware buttons failed to initialize!")
        else:
            logger.info("Hardware components initialization complete")
    
    def _write_action_to_file(self, action, extra_data=None):
        """Write an action to the action file for the main app to process"""
        try:
            # Read current actions
            with open(ACTION_FILE, 'r') as f:
                try:
                    actions = json.load(f)
                except json.JSONDecodeError:
                    actions = []
            
            # Add new action with timestamp
            action_data = {
                'action': action,
                'timestamp': datetime.now().isoformat(),
            }
            
            if extra_data:
                action_data.update(extra_data)
                
            actions.append(action_data)
            
            # Write back to file
            with open(ACTION_FILE, 'w') as f:
                json.dump(actions, f)
                
            logger.info(f"Action '{action}' written to file")
            return True
        except Exception as e:
            logger.error(f"Error writing action to file: {e}")
            return False
    
    def _handle_source_lang_button(self):
        """Handle source language button press - cycle through languages"""
        logger.info("Source language button pressed")
        self.last_interaction = datetime.now()
        self.last_usage_time = datetime.now()  # Update usage time
        
        # Write action to file
        self._write_action_to_file('source_language')
    
    def _handle_target_lang_button(self):
        """Handle target language button press - cycle through languages"""
        logger.info("Target language button pressed")
        self.last_interaction = datetime.now()
        self.last_usage_time = datetime.now()  # Update usage time
        
        # Write action to file
        self._write_action_to_file('target_language')
    
    def _handle_mic_button(self):
        """Handle microphone button press - toggle recording"""
        logger.info("Microphone button pressed")
        self.last_interaction = datetime.now()
        self.last_usage_time = datetime.now()  # Update usage time
        
        # Write action to file
        self._write_action_to_file('microphone')
    
    def _handle_mode_button(self):
        """Handle mode button press - switch between translation/assistant"""
        logger.info("Mode button pressed")
        self.last_interaction = datetime.now()
        self.last_usage_time = datetime.now()  # Update usage time
        
        # Write action to file
        self._write_action_to_file('mode')
    
    def _handle_motion_detected(self):
        """Handle motion detection - show random greeting only if not in use"""
        current_time = datetime.now()
        
        # Calculate time since last usage
        time_since_last_usage = (current_time - self.last_usage_time).total_seconds()
        
        # Only show greeting if:
        # 1. We're outside the motion cooldown period
        # 2. The device has been idle (not in use) for longer than our threshold
        # 3. The device is not currently being used (active buttons/etc)
        if ((current_time - self.last_motion_time).total_seconds() < self.motion_cooldown or 
            time_since_last_usage < self.idle_threshold or 
            self.is_in_use):
            logger.debug("Motion detected but skipping greeting - cooldown or in use")
            return
        
        logger.info("Motion detected, showing greeting (device is idle)")
        self.last_motion_time = current_time
        
        # Choose a random language
        lang = random.choice(['en', 'tl', 'ko'])
        # Choose a random greeting in that language
        greeting = random.choice(GREETINGS[lang])
        
        # Write greeting action to file
        self._write_action_to_file('greeting', {
            'text': greeting,
            'language': lang
        })
    
    def _check_usage_loop(self):
        """Background thread to check if the device is being used"""
        while True:
            time.sleep(1)  # Check every second
            current_time = datetime.now()
            
            # If there was interaction in the last 30 seconds, consider the device in use
            self.is_in_use = (current_time - self.last_interaction).total_seconds() < 30
    
    def shutdown(self):
        """Clean shutdown of hardware components"""
        self.is_active = False
        logger.info("Hardware control shutting down")


# Singleton instance
_hardware_control = None

def init_hardware():
    """Initialize hardware controls"""
    global _hardware_control
    
    if _hardware_control is None:
        _hardware_control = HardwareControl()
        return _hardware_control
    return _hardware_control

def get_hardware_control():
    """Get the hardware control instance"""
    global _hardware_control
    return _hardware_control
