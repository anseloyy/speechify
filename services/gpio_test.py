#!/usr/bin/env python3

from gpiozero import Button, MotionSensor
import time

# Define GPIO pin numbers
DEFAULT_SOURCE_LANG_BTN_PIN = 17  # GPIO17
DEFAULT_TARGET_LANG_BTN_PIN = 27  # GPIO27
DEFAULT_MIC_BTN_PIN = 22         # GPIO22
DEFAULT_MODE_BTN_PIN = 23        # GPIO23
DEFAULT_PIR_SENSOR_PIN = 5       # GPIO5

# Set up buttons and sensor with pull-up resistors (active when connected to ground)
source_lang_button = Button(DEFAULT_SOURCE_LANG_BTN_PIN, pull_up=True)
target_lang_button = Button(DEFAULT_TARGET_LANG_BTN_PIN, pull_up=True)
mic_button = Button(DEFAULT_MIC_BTN_PIN, pull_up=True)
mode_button = Button(DEFAULT_MODE_BTN_PIN, pull_up=True)
pir_sensor = MotionSensor(DEFAULT_PIR_SENSOR_PIN)

# Define button press callback functions
def source_lang_pressed():
    print("Source language button pressed!")

def target_lang_pressed():
    print("Target language button pressed!")

def mic_pressed():
    print("Microphone button pressed!")

def mode_pressed():
    print("Mode button pressed!")

def motion_detected():
    print("Motion detected!")

def motion_ended():
    print("Motion ended")

# Assign callbacks to buttons
source_lang_button.when_pressed = source_lang_pressed
target_lang_button.when_pressed = target_lang_pressed
mic_button.when_pressed = mic_pressed
mode_button.when_pressed = mode_pressed
pir_sensor.when_motion = motion_detected
pir_sensor.when_no_motion = motion_ended

# Main loop to keep program running
print("GPIO Test Running. Press buttons or trigger motion sensor to test.")
print("Press CTRL+C to exit")

try:
    # Keep the program running
    while True:
        time.sleep(0.1)
except KeyboardInterrupt:
    # Clean exit on CTRL+C
    print("\nExiting program")
