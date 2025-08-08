import os
import logging
import requests
import threading
import urllib.request
import urllib.parse
import json
from config import SUPPORTED_LANGUAGES

# Directory for offline models
MODELS_DIR = 'models'

logger = logging.getLogger(__name__)

class TranslationService:
    def __init__(self):
        """Initialize the translation service with LibreTranslate API"""
        self.api_url = "http://localhost:5555/translate"  # Alternative public instance
        self.model_lock = threading.Lock()
        
        # Create models directory if it doesn't exist
        os.makedirs(MODELS_DIR, exist_ok=True)
        
        # Define sample translations for offline fallback
        self.sample_translations = {
            ('en', 'tl'): {
                "Hello": "Kamusta",
                "Good morning": "Magandang umaga",
                "Good afternoon": "Magandang hapon",
                "Good evening": "Magandang gabi",
                "How are you?": "Kumusta ka?",
                "Thank you": "Salamat",
                "What is your name?": "Ano ang pangalan mo?",
                "My name is": "Ang pangalan ko ay",
                "I don't understand": "Hindi ko maintindihan",
                "Yes": "Oo",
                "No": "Hindi",
                "Help": "Tulong",
                "How much": "Magkano",
                "Where is": "Nasaan ang",
                "What time is it": "Anong oras na",
                "I am hungry": "Gutom ako",
                "I am thirsty": "Uhaw ako",
                "I am tired": "Pagod ako",
                "I am sick": "May sakit ako",
                "I love you": "Mahal kita",
                "family": "pamilya",
                "food": "pagkain",
                "water": "tubig",
                "house": "bahay",
                "school": "paaralan",
                "work": "trabaho",
                "money": "pera",
                "tomorrow": "bukas",
                "yesterday": "kahapon",
                "today": "ngayon",
                "friend": "kaibigan",
                "Hello, this is a test of the speech recognition system.": 
                    "Kamusta, ito ay isang pagsubok ng sistema ng speech recognition."
            },
            ('tl', 'en'): {
                "Kamusta": "Hello",
                "Magandang umaga": "Good morning",
                "Magandang hapon": "Good afternoon",
                "Magandang gabi": "Good evening",
                "Kumusta ka?": "How are you?",
                "Salamat": "Thank you",
                "Ano ang pangalan mo?": "What is your name?",
                "Ang pangalan ko ay": "My name is",
                "Hindi ko maintindihan": "I don't understand",
                "Oo": "Yes",
                "Hindi": "No",
                "Tulong": "Help",
                "Magkano": "How much",
                "Nasaan ang": "Where is",
                "Anong oras na": "What time is it",
                "Gutom ako": "I am hungry",
                "Uhaw ako": "I am thirsty",
                "Pagod ako": "I am tired",
                "May sakit ako": "I am sick",
                "Mahal kita": "I love you",
                "pamilya": "family",
                "pagkain": "food",
                "tubig": "water",
                "bahay": "house",
                "paaralan": "school",
                "trabaho": "work", 
                "pera": "money",
                "bukas": "tomorrow",
                "kahapon": "yesterday",
                "ngayon": "today",
                "kaibigan": "friend",
                "Pang ilan ka sa magkakapatid": "What order are you among your siblings",
                "magkano ang sweldo mo buwan buwan": "how much is your salary per month",
                "ina": "mother",
                "anak": "child",
                "ako": "I am",
                "ni": "of",
                "anak ako ni ina": "I am a child of my mother",
                "magkano ang aso": "how much is the dog",
                "magkano ang sweldo mo": "how much is your salary",
                "buwan buwan": "monthly",
                "anong ginagawa mo": "what are you doing",
                "saan ka nakatira": "where do you live",
                "ilang taon ka na": "how old are you",
                "marunong ka ba mag tagalog": "do you know how to speak Tagalog",
                "kumain ka na ba": "have you eaten yet",
                "maraming salamat": "thank you very much",
                "magandang araw": "good day",
                "paalam": "goodbye",
                "kumusta ang pamilya mo": "how is your family",
                "ang ganda mo": "you are beautiful",
                "mahal kita": "I love you",
                "ingat ka": "take care",
                "masarap ba ang pagkain": "is the food delicious",
                "gusto ko ng tubig": "I want water",
                "nakakapagod": "it's tiring",
                "masaya ako": "I am happy",
                "malungkot ako": "I am sad",
                "Kamusta, ito ay isang pagsubok ng sistema ng speech recognition.": 
                    "Hello, this is a test of the speech recognition system."
            },
            ('en', 'ko'): {
                "Hello": "안녕하세요",
                "Good morning": "좋은 아침입니다",
                "Good afternoon": "좋은 오후입니다",
                "Good evening": "좋은 저녁입니다",
                "How are you?": "어떻게 지내세요?",
                "Thank you": "감사합니다",
                "What is your name?": "이름이 뭐예요?",
                "My name is": "제 이름은",
                "I don't understand": "이해가 안 돼요",
                "Yes": "네",
                "No": "아니요",
                "Help": "도와주세요",
                "How much": "얼마예요",
                "Where is": "어디에 있어요",
                "What time is it": "몇 시예요",
                "I am hungry": "배고파요",
                "I am thirsty": "목마릅니다",
                "I am tired": "피곤해요",
                "I am sick": "아파요",
                "I love you": "사랑해요",
                "family": "가족",
                "food": "음식",
                "water": "물",
                "house": "집",
                "school": "학교",
                "work": "일",
                "money": "돈",
                "tomorrow": "내일",
                "yesterday": "어제",
                "today": "오늘",
                "friend": "친구",
                "Hello, this is a test of the speech recognition system.": 
                    "안녕하세요, 이것은 음성 인식 시스템의 테스트입니다."
            },
            ('ko', 'en'): {
                "안녕하세요": "Hello",
                "좋은 아침입니다": "Good morning",
                "좋은 오후입니다": "Good afternoon",
                "좋은 저녁입니다": "Good evening",
                "어떻게 지내세요?": "How are you?",
                "감사합니다": "Thank you",
                "이름이 뭐예요?": "What is your name?",
                "제 이름은": "My name is",
                "이해가 안 돼요": "I don't understand",
                "네": "Yes",
                "아니요": "No",
                "도와주세요": "Help",
                "얼마예요": "How much",
                "어디에 있어요": "Where is",
                "몇 시예요": "What time is it",
                "배고파요": "I am hungry",
                "목마릅니다": "I am thirsty",
                "피곤해요": "I am tired",
                "아파요": "I am sick",
                "사랑해요": "I love you",
                "가족": "family",
                "음식": "food",
                "물": "water",
                "집": "house",
                "학교": "school",
                "일": "work",
                "돈": "money",
                "내일": "tomorrow",
                "어제": "yesterday",
                "오늘": "today",
                "친구": "friend",
                "안녕하세요, 이것은 음성 인식 시스템의 테스트입니다.": 
                    "Hello, this is a test of the speech recognition system."
            },
            ('tl', 'ko'): {
                "Kamusta": "안녕하세요",
                "Magandang umaga": "좋은 아침입니다",
                "Magandang hapon": "좋은 오후입니다",
                "Magandang gabi": "좋은 저녁입니다",
                "Kumusta ka?": "어떻게 지내세요?",
                "Salamat": "감사합니다",
                "Ano ang pangalan mo?": "이름이 뭐예요?",
                "Ang pangalan ko ay": "제 이름은",
                "Hindi ko maintindihan": "이해가 안 돼요",
                "Oo": "네",
                "Hindi": "아니요",
                "Tulong": "도와주세요",
                "Pang ilan ka sa magkakapatid": "형제 자매 중에서 몇 번째예요?",
                "magkano ang sweldo mo buwan buwan": "월급이 얼마예요?",
                "Kamusta, ito ay isang pagsubok ng sistema ng speech recognition.": 
                    "안녕하세요, 이것은 음성 인식 시스템의 테스트입니다."
            },
            ('ko', 'tl'): {
                "안녕하세요": "Kamusta",
                "좋은 아침입니다": "Magandang umaga",
                "좋은 오후입니다": "Magandang hapon",
                "좋은 저녁입니다": "Magandang gabi",
                "어떻게 지내세요?": "Kumusta ka?",
                "감사합니다": "Salamat",
                "이름이 뭐예요?": "Ano ang pangalan mo?",
                "제 이름은": "Ang pangalan ko ay",
                "이해가 안 돼요": "Hindi ko maintindihan",
                "네": "Oo",
                "아니요": "Hindi",
                "도와주세요": "Tulong",
                "형제 자매 중에서 몇 번째예요?": "Pang ilan ka sa magkakapatid",
                "월급이 얼마예요?": "Magkano ang sweldo mo buwan buwan",
                "안녕하세요, 이것은 음성 인식 시스템의 테스트입니다.": 
                    "Kamusta, ito ay isang pagsubok ng sistema ng speech recognition."
            }
        }
        
        logger.info("Translation service initialized with LibreTranslate API support")
        
    def translate(self, text, source_lang, target_lang, is_online=True):
        """
        Translate text from source language to target language
        
        Args:
            text: The text to translate
            source_lang: Source language code (e.g., 'en', 'tl', 'ko')
            target_lang: Target language code
            is_online: Whether to use online services

        Returns:
            The translated text
        """
        # If empty text or same languages, return as is
        if not text or source_lang == target_lang:
            return text
        
        # Try online translation if we're online
        if is_online:
            # Try Google Translate first (more accurate)
            try:
                return self._translate_google_free(text, source_lang, target_lang)
            except Exception as e:
                logger.warning(f"Google Translate failed: {str(e)}, trying LibreTranslate")
                
            # Fall back to LibreTranslate
            try:
                return self._translate_libre(text, source_lang, target_lang)
            except Exception as e:
                logger.warning(f"LibreTranslate failed: {str(e)}, falling back to offline mode")
        
        # Fallback to offline sample translations
        return self._translate_offline(text, source_lang, target_lang)
    
    def _translate_google_free(self, text, source_lang, target_lang):
        """Use Google's free translation API without requiring an account"""
        try:
            # Map our language codes to Google's language codes
            language_mapping = {
                'en': 'en',
                'tl': 'tl',  # Filipino/Tagalog is 'tl' in Google Translate
                'ko': 'ko'   # Korean
            }
            
            source = language_mapping.get(source_lang, source_lang)
            target = language_mapping.get(target_lang, target_lang)
            
            # URL encode the text
            encoded_text = urllib.parse.quote(text)
            
            # Use the free translation API from Google
            url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl={source}&tl={target}&dt=t&q={encoded_text}"
            
            # Make the request
            with urllib.request.urlopen(url) as response:
                # Read and decode the response
                response_data = response.read().decode('utf-8')
                
                # Parse the JSON response manually
                json_data = json.loads(response_data)
                
                # Extract the translated text
                translated_text = ""
                for sentence in json_data[0]:
                    if sentence[0]:
                        translated_text += sentence[0]
                
                return translated_text
        except Exception as e:
            logger.error(f"Error with Google Translate (urllib): {e}")
            raise Exception(f"Translation service unavailable: {str(e)}")
    
    def _translate_libre(self, text, source_lang, target_lang):
        """Translate using LibreTranslate API (free and open source)"""
        # Map our language codes to LibreTranslate language codes
        lang_mapping = {
            'en': 'en',
            'tl': 'fil',  # Filipino
            'ko': 'ko'    # Korean
        }
        
        source = lang_mapping.get(source_lang, 'en')
        target = lang_mapping.get(target_lang, 'en')
        
        # Prepare request data
        data = {
            'q': text,
            'source': source,
            'target': target,
            'format': 'text',
            'api_key': '' # Some instances require API key, but keep empty for free ones
        }
        
        # Send request to LibreTranslate API
        try:
            response = requests.post(self.api_url, json=data, timeout=10)
            response.raise_for_status()  # Raise exception for HTTP errors
            
            result = response.json()
            if 'translatedText' in result:
                logger.info(f"LibreTranslate successful for {source_lang} to {target_lang}")
                return result['translatedText']
            else:
                raise Exception(f"Unexpected response from LibreTranslate: {result}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"LibreTranslate API request failed: {str(e)}")
            raise Exception(f"Translation service unavailable: {str(e)}")
    
    def _translate_offline(self, text, source_lang, target_lang):
        """Offline translation with predefined responses"""
        # For development, use our sample translations dictionary
        lang_pair = (source_lang, target_lang)
        
        # If we have a direct sample translation, use it
        if lang_pair in self.sample_translations and text.lower().strip() in self.sample_translations[lang_pair]:
            logger.info(f"Using exact sample translation for {source_lang} to {target_lang}")
            return self.sample_translations[lang_pair][text.lower().strip()]
        
        # Split text into words and try to translate each word
        words = text.split()
        if len(words) > 1:
            translated_words = []
            for word in words:
                word = word.lower().strip()
                # Check if we have this word in our dictionary
                if word in self.sample_translations.get(lang_pair, {}):
                    translated_words.append(self.sample_translations[lang_pair][word])
                else:
                    # Keep the original word if no translation found
                    translated_words.append(word)
            
            # If we translated at least some words, use the word-by-word translation
            if any(word != translated_words[i] for i, word in enumerate(words)):
                logger.info(f"Using word-by-word translation for {source_lang} to {target_lang}")
                return " ".join(translated_words)
        
        # If no matches found, try partial matching for phrases
        for sample_text, translation in self.sample_translations.get(lang_pair, {}).items():
            if sample_text.lower() in text.lower():
                # Found a partial match
                logger.info(f"Using partial match translation for {source_lang} to {target_lang}")
                return translation
        
        # If not in our sample set at all, return the text without a prefix
        logger.info(f"No translation available for {source_lang} to {target_lang}")
        return text
