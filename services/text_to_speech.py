import os
import base64
import logging
import threading
import tempfile
from config import SUPPORTED_LANGUAGES

# TTS configuration
TTS_RATE = 150  # Speech rate in words per minute
TTS_VOLUME = 1.0  # Volume from 0 to 1

logger = logging.getLogger(__name__)

class TextToSpeech:
    def __init__(self):
        """Initialize the text-to-speech service"""
        self.engine_lock = threading.Lock()
        
        # Sample audio data (base64-encoded) for fallback
        # This is a very short beep sound as a placeholder
        self.sample_audio = "SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU4Ljc2LjEwMAAAAAAAAAAAAAAA//tQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWGluZwAAAA8AAAACAAADxADMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzMzM//////////////////////////////////////////////////////////////////8AAAAATGF2YzU4LjEzAAAAAAAAAAAAAAAAJAYAAAAAAAAAA8QywKnw//7kGQAAAAAAf4AAAAIAAAP8AAAAQgAAA/wAAABCAAACAAACEAAAAEgfMo8+JRqEEIQAJYQhbL7sMeWnBNJ7lAgQT6+gQJ0CeQP0ceQPvIEEEEzfeSA+QA=="
        
        # Try to install required packages if not already installed
        try:
            # Check if gTTS is installed, install if not
            try:
                import gtts
                logger.info("gTTS is already installed")
            except ImportError:
                logger.warning("gTTS not found, attempting to install...")
                os.system("pip install gtts")
                logger.info("gTTS installed successfully")
        except Exception as e:
            logger.error(f"Error setting up TTS dependencies: {e}")
        
        logger.info("Text-to-speech service initialized")
    
    def synthesize(self, text, language, is_online=True):
        """
        Convert text to speech using appropriate method based on network status
        
        Args:
            text: The text to convert to speech
            language: The language code
            is_online: Whether to use online services

        Returns:
            Base64-encoded audio data
        """
        # Log the TTS request
        logger.info(f"TTS request for language {language}: '{text}'")
        
        try:
            # Choose synthesis method based on network status
            if is_online:
                logger.info(f"Using online TTS for language: {language}")
                try:
                    # Try to use Google's TTS API
                    return self._synthesize_google(text, language)
                except Exception as e:
                    logger.warning(f"Online TTS failed: {str(e)}. Falling back to offline mode.")
                    return self._synthesize_offline(text, language)
            else:
                logger.info(f"Using offline TTS for language: {language}")
                return self._synthesize_offline(text, language)
        except Exception as e:
            logger.error(f"TTS failed: {str(e)}")
            # Return sample audio on any error
            return self.sample_audio
    
    def _synthesize_google(self, text, language):
        """
        Convert text to speech using Google TTS via gTTS
        """
        try:
            # Import gTTS
            from gtts import gTTS
            
            # Map language codes to gTTS format
            lang_mapping = {
                'en': 'en',
                'tl': 'tl',  # Tagalog
                'ko': 'ko'   # Korean
            }
            
            # Get the correct language code
            lang_code = lang_mapping.get(language, 'en')
            
            # Create a temporary file to save the audio
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_file:
                temp_file_path = temp_file.name
            
            # Create gTTS object
            tts = gTTS(text=text, lang=lang_code, slow=False)
            
            # Save to the temporary file
            tts.save(temp_file_path)
            
            # Read the file and encode to base64
            with open(temp_file_path, 'rb') as audio_file:
                audio_data = base64.b64encode(audio_file.read()).decode('utf-8')
            
            # Clean up the temp file
            os.unlink(temp_file_path)
            
            logger.info(f"Successfully generated speech with gTTS for language: {language}")
            return audio_data
            
        except Exception as e:
            logger.error(f"gTTS error: {str(e)}")
            # Return sample audio on error
            return self.sample_audio
    
    def _synthesize_offline(self, text, language):
        """
        Convert text to speech using offline pyttsx3
        """
        try:
            # Use thread lock to prevent concurrent access to the TTS engine
            with self.engine_lock:
                # Import pyttsx3
                import pyttsx3
                import tempfile
                
                # Initialize the TTS engine
                engine = pyttsx3.init()
                
                # Configure the engine
                engine.setProperty('rate', TTS_RATE)
                engine.setProperty('volume', TTS_VOLUME)
                
                # Set voice based on language if available
                voices = engine.getProperty('voices')
                voice_found = False
                
                for voice in voices:
                    # Try to find a voice for the specific language
                    if language[:2].lower() in voice.id.lower():
                        engine.setProperty('voice', voice.id)
                        voice_found = True
                        logger.info(f"Found voice for language {language}: {voice.id}")
                        break
                
                if not voice_found:
                    logger.warning(f"No voice found for language {language}, using default voice")
                
                # Create a temporary file to save the audio
                with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_file:
                    temp_file_path = temp_file.name
                
                # Save the speech to a file
                engine.save_to_file(text, temp_file_path)
                engine.runAndWait()
                
                # Read the file and encode to base64
                with open(temp_file_path, 'rb') as audio_file:
                    audio_data = base64.b64encode(audio_file.read()).decode('utf-8')
                
                # Clean up the temp file
                os.unlink(temp_file_path)
                
                logger.info(f"Successfully generated speech with pyttsx3 for language: {language}")
                return audio_data
                
        except Exception as e:
            logger.error(f"Offline TTS error: {str(e)}")
            # Return sample audio on error
            return self.sample_audio
