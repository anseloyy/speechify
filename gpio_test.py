#!/usr/bin/env python3
"""
Simple test script for GPIO pins using gpiozero
This script tests the following pins:
- Source Language Button: GPIO17
- Target Language Button: GPIO27 
- Microphone Button: GPIO22
- Mode Button: GPIO23
- PIR Sensor: GPIO4
"""

from gpiozero import Button, MotionSensor
from signal import pause
import time
import sys

# Function to safely initialize a device
def safe_init(device_class, pin, device_name):
    try:
        device = device_class(pin)
        print(f"? {device_name} (GPIO{pin}) initialized successfully")
        return device
    except Exception as e:
        print(f"? Error initializing {device_name} (GPIO{pin}): {str(e)}")
        return None

# Define the pins with error handling
print("\nInitializing devices...")
source_lang_button = safe_init(Button, 17, "Source Language Button")
target_lang_button = safe_init(Button, 27, "Target Language Button")
mic_button = safe_init(Button, 22, "Microphone Button")
mode_button = safe_init(Button, 23, "Mode Button")
pir_sensor = safe_init(MotionSensor, 4, "PIR Sensor")

# Check if any devices failed to initialize
failed_devices = [
    device for device, name in [
        (source_lang_button, "Source Language Button"),
        (target_lang_button, "Target Language Button"),
        (mic_button, "Microphone Button"),
        (mode_button, "Mode Button"),
        (pir_sensor, "PIR Sensor")
    ] if device is None
]

if failed_devices:
    print("\nSome devices failed to initialize. Continue with available devices? (y/n)")
    response = input().lower()
    if response != 'y':
        print("Test aborted.")
        sys.exit(1)

# Define callback functions
def source_button_pressed():
    print("Source Language Button pressed!")

def target_button_pressed():
    print("Target Language Button pressed!")

def mic_button_pressed():
    print("Microphone Button pressed!")

def mode_button_pressed():
    print("Mode Button pressed!")

def motion_detected():
    print("Motion detected!")

def motion_ended():
    print("Motion ended!")

# Assign callbacks to events (only for devices that were initialized)
if source_lang_button:
    source_lang_button.when_pressed = source_button_pressed
if target_lang_button:
    target_lang_button.when_pressed = target_button_pressed
if mic_button:
    mic_button.when_pressed = mic_button_pressed
if mode_button:
    mode_button.when_pressed = mode_button_pressed
if pir_sensor:
    pir_sensor.when_motion = motion_detected
    pir_sensor.when_no_motion = motion_ended

# Print instructions
print("\nGPIO Test Script Running")
print("Press Ctrl+C to exit")
print("====================")
print("Working devices:")
if source_lang_button:
    print("- Source Language Button (GPIO17)")
if target_lang_button:
    print("- Target Language Button (GPIO27)")
if mic_button:
    print("- Microphone Button (GPIO22)")
if mode_button:
    print("- Mode Button (GPIO23)")
if pir_sensor:
    print("- PIR Sensor (GPIO4) - Move in front to trigger")
print("====================")

# Alternative approach for PIR sensor
if pir_sensor is None:
    print("\nSince the PIR sensor initialization failed, you can try testing it separately with:")
    print("sudo python3 -c \"from gpiozero import MotionSensor; from time import sleep; " +
          "pir = MotionSensor(4); print('PIR sensor ready, move in front to test'); " + 
          "while True: print('Motion detected!' if pir.motion_detected else 'No motion', end='\\r'); sleep(0.1)\"")

# Keep the program running
try:
    if any([source_lang_button, target_lang_button, mic_button, mode_button, pir_sensor]):
        print("\nTest running! Press buttons to see results.")
        pause()
    else:
        print("\nNo devices were successfully initialized. Exiting.")
except KeyboardInterrupt:
    print("\nTest ended by user")
    print("All GPIO pins have been cleaned up automatically by gpiozero")
