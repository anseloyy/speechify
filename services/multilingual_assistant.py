import logging

logger = logging.getLogger(__name__)

class MultilingualAssistant:
    def __init__(self, translator, ai_assistant, tts_service=None):
        """
        Initialize the multilingual assistant
        
        Args:
            translator: Instance of TranslationService
            ai_assistant: Instance of AIAssistant
            tts_service: Optional instance of TextToSpeech service
        """
        self.translator = translator
        self.ai_assistant = ai_assistant
        self.tts_service = tts_service
        
        # Default to English
        self.user_language = 'en'
        logger.info("Multilingual Assistant initialized")
    
    def set_language(self, language_code):
        """
        Set the user's preferred language
        
        Args:
            language_code: The language code (e.g., 'en', 'tl', 'ko')
        """
        # Update the user's language
        self.user_language = language_code
        
        # Also update the AI assistant's language for appropriate responses
        self.ai_assistant.set_language(language_code)
        logger.info(f"Multilingual Assistant language set to: {language_code}")
    
    def process(self, text, source_language=None, is_online=True):
        """
        Process text with full translation workflow
        
        Args:
            text: The input text to process
            source_language: Source language code (defaults to user_language if None)
            is_online: Whether online translation is available
            
        Returns:
            dict: Contains original and translated inputs and outputs
        """
        # Use the provided source language or default to user language
        input_language = source_language if source_language else self.user_language
        
        # Track all stages of the process for debugging and UI feedback
        result = {
            'original_input': text,
            'input_language': input_language,
            'english_input': None,
            'english_response': None,
            'translated_response': None,
            'response_language': input_language  # Response in same language as input
        }
        
        # Step 1: If not English, translate input to English
        if input_language != 'en':
            logger.info(f"Translating input from {input_language} to English")
            english_text = self.translator.translate(text, input_language, 'en', is_online)
            result['english_input'] = english_text
        else:
            english_text = text
            result['english_input'] = text
        
        # Step 2: Process with the AI assistant in English
        logger.info("Processing with AI assistant in English")
        english_response = self.ai_assistant.process(english_text, language='en')
        result['english_response'] = english_response
        
        # Step 3: If not English, translate response back to original language
        if input_language != 'en':
            logger.info(f"Translating response from English to {input_language}")
            translated_response = self.translator.translate(
                english_response, 'en', input_language, is_online
            )
            result['translated_response'] = translated_response
        else:
            result['translated_response'] = english_response
        
        return result
