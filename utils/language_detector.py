import logging
import re
from config import SUPPORTED_LANGUAGES

logger = logging.getLogger(__name__)

class LanguageDetector:
    def __init__(self):
        """Initialize the language detector in simulation mode"""
        logger.info("Language detector initialized in simulation mode")
        
        # Simple pattern matching for language detection
        self.language_patterns = {
            'en': [
                r'\b(the|a|an|in|on|at|for|to|with|by|is|are|was|were|have|has|had)\b',
                r'\b(hello|hi|good|thanks|thank you|please|sorry|excuse me)\b',
                r'\b(what|when|where|who|why|how)\b'
            ],
            'tl': [
                r'\b(ang|ng|sa|ay|na|mga|ito|iyon|ko|mo|niya|amin|namin|atin|natin)\b',
                r'\b(kamusta|oo|hindi|salamat|pasensya|magandang|umaga|hapon|gabi)\b'
            ],
            'ko': [
                r'[가-힣]+',
                r'\b(안녕하세요|감사합니다|죄송합니다|네|아니오)\b'
            ]
        }
    
    def detect(self, text):
        """
        Detect the language of the input text (simple rule-based detection)
        
        Args:
            text: The text to analyze

        Returns:
            The detected language code (e.g., 'en', 'tl', 'ko')
        """
        try:
            scores = {lang: 0 for lang in SUPPORTED_LANGUAGES.keys()}
            
            # Korean uses a unique character set, check for it first
            if re.search(r'[가-힣]', text):
                logger.debug("Korean characters detected")
                return 'ko'
            
            # Score based on pattern matching
            for lang, patterns in self.language_patterns.items():
                for pattern in patterns:
                    matches = re.findall(pattern, text, re.IGNORECASE)
                    scores[lang] += len(matches)
            
            # Get the language with the highest score
            max_score = 0
            detected_lang = 'en'  # Default to English
            
            for lang, score in scores.items():
                if score > max_score:
                    max_score = score
                    detected_lang = lang
            
            logger.debug(f"Detected language: {detected_lang} (score: {max_score})")
            return detected_lang
        
        except Exception as e:
            logger.error(f"Language detection error: {str(e)}")
            return 'en'  # Default to English on error
