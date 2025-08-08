"""
Configuration settings for the Speechify application.
"""

import os
from pathlib import Path

# Load environment variables from .env file if present
env_path = Path('.') / '.env'
if env_path.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(dotenv_path=env_path)
    except ImportError:
        print("dotenv module not available, using environment variables as is")

# Application settings
DEBUG = os.environ.get('FLASK_ENV') == 'development'
PORT = int(os.environ.get('PORT', 5000))
HOST = os.environ.get('HOST', '0.0.0.0')

# Translation service settings
LIBRETRANSLATE_URL = os.environ.get('LIBRETRANSLATE_URL', 'http://localhost:5555/translate')
LIBRETRANSLATE_API_KEY = os.environ.get('LIBRETRANSLATE_API_KEY', '')
FALLBACK_TRANSLATIONS = {
    'en': {
        'tl': {
            'hello': 'kumusta',
            'goodbye': 'paalam',
            'thank you': 'salamat',
            'yes': 'oo',
            'no': 'hindi',
            'please': 'pakiusap',
            'help': 'tulong',
            'how are you': 'kumusta ka',
            'my name is': 'ang pangalan ko ay',
            'welcome': 'maligayang pagdating',
            'good morning': 'magandang umaga',
            'good afternoon': 'magandang hapon',
            'good evening': 'magandang gabi',
            'excuse me': 'paumanhin',
            'sorry': 'pasensya na',
            'I don\'t understand': 'hindi ko naiintindihan',
            'where is': 'nasaan ang',
            'how much': 'magkano',
            'I need': 'kailangan ko',
            'water': 'tubig'
        },
        'ko': {
            'hello': '안녕하세요',
            'goodbye': '안녕히 가세요',
            'thank you': '감사합니다',
            'yes': '예',
            'no': '아니요',
            'please': '부탁합니다',
            'help': '도움',
            'how are you': '어떻게 지내세요',
            'my name is': '제 이름은',
            'welcome': '환영합니다',
            'good morning': '좋은 아침입니다',
            'good afternoon': '좋은 오후입니다',
            'good evening': '좋은 저녁입니다',
            'excuse me': '실례합니다',
            'sorry': '죄송합니다',
            'I don\'t understand': '이해하지 못했습니다',
            'where is': '어디에 있습니까',
            'how much': '얼마입니까',
            'I need': '필요합니다',
            'water': '물'
        }
    },
    'tl': {
        'en': {
            'kumusta': 'hello',
            'paalam': 'goodbye',
            'salamat': 'thank you',
            'oo': 'yes',
            'hindi': 'no',
            'pakiusap': 'please',
            'tulong': 'help',
            'kumusta ka': 'how are you',
            'ang pangalan ko ay': 'my name is',
            'maligayang pagdating': 'welcome',
            'magandang umaga': 'good morning',
            'magandang hapon': 'good afternoon',
            'magandang gabi': 'good evening',
            'paumanhin': 'excuse me',
            'pasensya na': 'sorry',
            'hindi ko naiintindihan': 'I don\'t understand',
            'nasaan ang': 'where is',
            'magkano': 'how much',
            'kailangan ko': 'I need',
            'tubig': 'water'
        },
        'ko': {
            'kumusta': '안녕하세요',
            'paalam': '안녕히 가세요',
            'salamat': '감사합니다',
            'oo': '예',
            'hindi': '아니요',
            'pakiusap': '부탁합니다',
            'tulong': '도움',
            'kumusta ka': '어떻게 지내세요',
            'ang pangalan ko ay': '제 이름은',
            'maligayang pagdating': '환영합니다',
            'magandang umaga': '좋은 아침입니다',
            'magandang hapon': '좋은 오후입니다',
            'magandang gabi': '좋은 저녁입니다',
            'paumanhin': '실례합니다',
            'pasensya na': '죄송합니다',
            'hindi ko naiintindihan': '이해하지 못했습니다',
            'nasaan ang': '어디에 있습니까',
            'magkano': '얼마입니까',
            'kailangan ko': '필요합니다',
            'tubig': '물'
        }
    },
    'ko': {
        'en': {
            '안녕하세요': 'hello',
            '안녕히 가세요': 'goodbye',
            '감사합니다': 'thank you',
            '예': 'yes',
            '아니요': 'no',
            '부탁합니다': 'please',
            '도움': 'help',
            '어떻게 지내세요': 'how are you',
            '제 이름은': 'my name is',
            '환영합니다': 'welcome',
            '좋은 아침입니다': 'good morning',
            '좋은 오후입니다': 'good afternoon',
            '좋은 저녁입니다': 'good evening',
            '실례합니다': 'excuse me',
            '죄송합니다': 'sorry',
            '이해하지 못했습니다': 'I don\'t understand',
            '어디에 있습니까': 'where is',
            '얼마입니까': 'how much',
            '필요합니다': 'I need',
            '물': 'water'
        },
        'tl': {
            '안녕하세요': 'kumusta',
            '안녕히 가세요': 'paalam',
            '감사합니다': 'salamat',
            '예': 'oo',
            '아니요': 'hindi',
            '부탁합니다': 'pakiusap',
            '도움': 'tulong',
            '어떻게 지내세요': 'kumusta ka',
            '제 이름은': 'ang pangalan ko ay',
            '환영합니다': 'maligayang pagdating',
            '좋은 아침입니다': 'magandang umaga',
            '좋은 오후입니다': 'magandang hapon',
            '좋은 저녁입니다': 'magandang gabi',
            '실례합니다': 'paumanhin',
            '죄송합니다': 'pasensya na',
            '이해하지 못했습니다': 'hindi ko naiintindihan',
            '어디에 있습니까': 'nasaan ang',
            '얼마입니까': 'magkano',
            '필요합니다': 'kailangan ko',
            '물': 'tubig'
        }
    }
}

# Use offline mode by default
USE_GOOGLE_APIS = False

# System settings
SYSTEM_CHECK_INTERVAL = 5  # in seconds
NETWORK_CHECK_INTERVAL = 60  # in seconds

# Supported languages
SUPPORTED_LANGUAGES = {
    'en': {
        'name': 'English',
        'stt_code': 'en-US',
        'tts_code': 'en-US'
    },
    'tl': {
        'name': 'Filipino',
        'stt_code': 'fil-PH',
        'tts_code': 'fil-PH'
    },
    'ko': {
        'name': 'Korean',
        'stt_code': 'ko-KR',
        'tts_code': 'ko-KR'
    }
}

# Language codes for Google services
GOOGLE_LANGUAGE_CODES = {
    'en': 'en-US',
    'tl': 'fil-PH',
    'ko': 'ko-KR'
}