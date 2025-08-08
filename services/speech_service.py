import os
import logging
import tempfile
import threading
import base64
from config import SUPPORTED_LANGUAGES

# Set up constants for offline models
MODELS_DIR = 'models'
WHISPER_MODEL_SIZE = 'base'

logger = logging.getLogger(__name__)

class SpeechService:
    def __init__(self):
        """Initialize the speech service with mock implementation"""
        self.google_client = None
        self.whisper_model = None
        self.whisper_lock = threading.Lock()
        
        # Create models directory if it doesn't exist
        os.makedirs(MODELS_DIR, exist_ok=True)
        
        logger.info("Speech service initialized in simulation mode")

    def transcribe(self, audio_file, language_code, is_online=True):
        """
        Transcribe speech to text using appropriate method based on network status
        
        Args:
            audio_file: The audio file to transcribe
            language_code: The language code of the audio
            is_online: Whether to use online services

        Returns:
            The transcribed text
        """
        # Get the correct language code for STT
        lang_key = next((k for k, v in SUPPORTED_LANGUAGES.items() if v['stt_code'] == language_code), 'en')
        
        # Save file to temp location 
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            audio_file.save(temp_file.name)
            temp_file_path = temp_file.name
            
        try:
            # Choose transcription method based on network status
            if is_online:
                logger.info(f"Using online speech recognition for language: {language_code}")
                try:
                    # Try to use Google's API (not implemented in demo mode)
                    # In a real implementation, this would call Google's API
                    return self._transcribe_google(temp_file_path, language_code)
                except Exception as e:
                    logger.warning(f"Online transcription failed: {str(e)}. Falling back to offline mode.")
                    return self._transcribe_whisper(temp_file_path, language_code)
            else:
                logger.info(f"Using offline speech recognition for language: {language_code}")
                return self._transcribe_whisper(temp_file_path, language_code)
                
        finally:
            # Clean up temp file
            try:
                os.unlink(temp_file_path)
            except Exception as e:
                logger.error(f"Error removing temp file: {str(e)}")
                
        # This code should not be reached if everything works correctly
        logger.error("Transcription failed with unknown error")
        raise Exception("Transcription failed")

    def _transcribe_google(self, audio_file, language_code):
        """
        Transcribe using Google Speech-to-Text API
        
        This method would normally use the Google Cloud Speech-to-Text API.
        In a real implementation on Raspberry Pi, uncomment the code below:
        
        ```
        # Lazy-load the Google Cloud Speech client
        if not self.google_client:
            try:
                from google.cloud import speech
                self.google_client = speech.SpeechClient()
            except ImportError:
                logger.error("Google Cloud Speech library not installed")
                raise Exception("Google Cloud Speech library not installed")
            
        # Read the audio file
        with open(audio_file, "rb") as audio_file:
            content = audio_file.read()
            
        # Configure the request
        audio = speech.RecognitionAudio(content=content)
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=16000,
            language_code=language_code,
        )
        
        # Send the request
        response = self.google_client.recognize(config=config, audio=audio)
        
        # Process the response
        transcript = ""
        for result in response.results:
            transcript += result.alternatives[0].transcript
            
        return transcript
        ```
        """
        # For development/demo, we'll return a fixed response based on the language
        sample_texts = {
            'en': "Hello, this is the online speech recognition system using cloud services.",
            'tl': "Kamusta, ito ang online na sistema ng speech recognition gamit ang cloud services.",
            'ko': "안녕하세요, 이것은 클라우드 서비스를 사용하는 온라인 음성 인식 시스템입니다."
        }
        
        # Get the language key from the language code
        lang_key = language_code[:2]
        if lang_key == 'fil':
            lang_key = 'tl'
            
        logger.info(f"Simulated Google transcription for language: {lang_key}")
        return sample_texts.get(lang_key, sample_texts['en'])

    def _transcribe_whisper(self, audio_file, language_code):
        """
        Transcribe using offline Whisper model
        
        On Raspberry Pi, this will use the installed whisper package.
        For this demo, we're returning simulated responses.
        
        In a full implementation on Raspberry Pi, uncomment the code below:
        
        ```
        # Import whisper only when needed to save memory
        if not self.whisper_model:
            try:
                import whisper
                with self.whisper_lock:  # Thread safety for model loading
                    if not self.whisper_model:  # Double-check after acquiring lock
                        logger.info(f"Loading Whisper {WHISPER_MODEL_SIZE} model...")
                        self.whisper_model = whisper.load_model(WHISPER_MODEL_SIZE, download_root=MODELS_DIR)
                        logger.info("Whisper model loaded")
            except ImportError:
                logger.error("Whisper package not installed. Install with: pip install openai-whisper")
                raise Exception("Whisper package not installed")
        
        # Process the audio file with whisper
        with self.whisper_lock:  # Thread safety for inference
            result = self.whisper_model.transcribe(audio_file, language=language_code[:2])
            return result["text"]
        ```
        """
        # For development/demo, we'll return a fixed response based on the language
        sample_texts = {
            'en': "Hello, this is the offline speech recognition system running locally.",
            'tl': "Kamusta, ito ang offline na sistema ng speech recognition na tumatakbo sa lokal.",
            'ko': "안녕하세요, 이것은 로컬에서 실행되는 오프라인 음성 인식 시스템입니다."
        }
        
        # Get the language key from the language code
        lang_key = language_code[:2]
        if lang_key == 'fil':
            lang_key = 'tl'
            
        logger.info(f"Simulated offline transcription for language: {lang_key}")
        return sample_texts.get(lang_key, sample_texts['en'])
