"""
Test script for hardware integration.
This script tests the REST API endpoints.
"""

import time
import logging
import requests
import json

# Configure logging
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_server_connection():
    """Test if the server is running and accessible"""
    try:
        response = requests.get('http://localhost:5000')
        print(f"Server response: {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error connecting to server: {e}")
        return False

def test_translation():
    """Test the translation functionality"""
    try:
        print("Testing translation...")
        data = {
            "text": "Hello world",
            "source_language": "en",
            "target_language": "ko"
        }
        
        response = requests.post(
            'http://localhost:5000/translate',
            json=data
        )
        
        result = response.json()
        print(f"Translation result: {result}")
        
        return True
    except Exception as e:
        print(f"Error testing translation: {e}")
        return False

def test_ai_assistant():
    """Test the AI assistant functionality"""
    try:
        print("Testing AI assistant...")
        data = {
            "text": "Tell me about the weather",
            "language": "en"
        }
        
        response = requests.post(
            'http://localhost:5000/ai_assistant',
            json=data
        )
        
        result = response.json()
        print(f"AI response: {result}")
        
        return True
    except Exception as e:
        print(f"Error testing AI assistant: {e}")
        return False

def test_system_status():
    """Test the system status endpoint"""
    try:
        print("Testing system status...")
        response = requests.get('http://localhost:5000/system_status')
        result = response.json()
        print(f"System status: {result}")
        
        return True
    except Exception as e:
        print(f"Error testing system status: {e}")
        return False

if __name__ == "__main__":
    if test_server_connection():
        print("Server connection successful.")
        
        # Run the tests
        test_translation()
        test_ai_assistant()
        test_system_status()
        
        print("API tests complete.")
    else:
        print("Server connection failed.")