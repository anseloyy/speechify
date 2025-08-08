import os
import logging
import threading
import random

# Define constants for AI models
MODELS_DIR = 'models'
GGUF_MODEL_PATH = os.path.join(MODELS_DIR, 'tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf')

logger = logging.getLogger(__name__)

class AIAssistant:
    def __init__(self):
        """Initialize the AI assistant with local LLM capability"""
        # Create models directory if it doesn't exist
        os.makedirs(MODELS_DIR, exist_ok=True)
        
        # Thread safety for model loading/inference
        self.llm_lock = threading.Lock()
        self.llm_model = None
        
        # For language-specific responses
        self.language = 'en'  # Default language
        
        # Sample responses for development and offline mode
        self.sample_responses = {
            "en": {  # English responses
                "hello": [
                    "Hello! How can I help you today?",
                    "Hi there! What can I assist you with?",
                    "Greetings! How may I be of service?"
                ],
                "how are you": [
                    "I'm functioning well, thank you for asking! How are you?",
                    "I'm operating at optimal capacity. How can I help you today?",
                    "I'm doing well, thanks! What can I do for you?"
                ],
                "what is your name": [
                    "I'm an AI assistant designed to help with translation and voice services.",
                    "I'm your multilingual assistant, designed to help with translations and voice interaction.",
                    "You can call me Speechify, your multilingual AI companion."
                ],
                "tell me a joke": [
                    "Why did the scarecrow win an award? Because he was outstanding in his field!",
                    "What do you call a fake noodle? An impasta!",
                    "How does a penguin build its house? Igloos it together!"
                ],
                "weather": [
                    "I'm sorry, I don't have access to real-time weather data in this demonstration mode.",
                    "As a demo, I can't access current weather information. I'd be happy to help with translations though!",
                    "In a full implementation, I could connect to a weather API. For now, I'm focused on translation services."
                ],
                "default": [
                    "I understand you said: '{text}'. How can I help you with that?",
                    "I'm your AI assistant. In a full implementation, I would use a GGUF model for more intelligent responses.",
                    "Thanks for your message. How can I assist you today?"
                ]
            },
            "tl": {  # Filipino/Tagalog responses
                "hello": [
                    "Kamusta! Paano kita matutulungan ngayon?",
                    "Kamusta ka! Ano ang maitutulong ko sa iyo?",
                    "Magandang araw! Ano ang kailangan mo?"
                ],
                "how are you": [
                    "Mabuti naman ako, salamat sa pagtatanong! Kumusta ka?",
                    "Maayos ang aking operasyon. Paano kita matutulungan ngayon?",
                    "Mabuti ako, salamat! Ano ang maitutulong ko sa iyo?"
                ],
                "what is your name": [
                    "Ako ay isang AI assistant na dinisenyo upang tumulong sa mga serbisyo ng pagsasalin at boses.",
                    "Ako ang iyong multilingual na assistant, dinisenyo upang tumulong sa mga pagsasalin at pakikipag-ugnayan sa boses.",
                    "Maaari mo akong tawaging Speechify, ang iyong multilingual na AI companion."
                ],
                "tell me a joke": [
                    "Bakit umalis ang libro sa school? Kasi lagi siyang tine-test!",
                    "Ano ang tawag sa maliit na pera? Barya-nihan!",
                    "Anong hayop ang pinaka-magaling mag basketball? Ang BalLobster!"
                ],
                "weather": [
                    "Paumanhin, wala akong access sa real-time na data ng panahon sa demonstration mode na ito.",
                    "Bilang demo, hindi ako maka-access sa kasalukuyang impormasyon ng panahon. Masaya akong tumulong sa mga pagsasalin!",
                    "Sa isang kumpletong implementasyon, maaari akong kumonekta sa isang weather API. Sa ngayon, nakatuon ako sa mga serbisyo ng pagsasalin."
                ],
                "default": [
                    "Naiintindihan ko na sinabi mo: '{text}'. Paano kita matutulungan dito?",
                    "Ako ang iyong AI assistant. Sa isang kumpletong implementasyon, gagamit ako ng GGUF model para sa mas matalinong mga tugon.",
                    "Salamat sa iyong mensahe. Paano kita matutulungan ngayon?"
                ]
            },
            "ko": {  # Korean responses
                "hello": [
                    "안녕하세요! 오늘 어떻게 도와드릴까요?",
                    "안녕하세요! 무엇을 도와드릴까요?",
                    "반갑습니다! 어떤 서비스가 필요하신가요?"
                ],
                "how are you": [
                    "잘 지내고 있습니다, 감사합니다! 당신은 어떠신가요?",
                    "최적의 상태로 작동 중입니다. 오늘 어떻게 도와드릴까요?",
                    "잘 지내고 있습니다, 감사합니다! 무엇을 도와드릴까요?"
                ],
                "what is your name": [
                    "저는 번역 및 음성 서비스를 도와주도록 설계된 AI 어시스턴트입니다.",
                    "저는 다국어를 지원하는 어시스턴트로, 번역과 음성 상호작용을 도와드립니다.",
                    "저를 Speechify라고 부르세요, 당신의 다국어 AI 동반자입니다."
                ],
                "tell me a joke": [
                    "왜 컴퓨터는 목이 마를까요? 그것은 항상 네트워크를 마시기 때문입니다!",
                    "왜 수학책은 항상 슬플까요? 그것은 너무 많은 문제가 있기 때문입니다!",
                    "어떤 사람이 주차장에서 건빵을 만들고 있었어요. 주차빵이요!"
                ],
                "weather": [
                    "죄송합니다만, 이 데모 모드에서는 실시간 날씨 데이터에 접근할 수 없습니다.",
                    "데모 버전으로, 현재 날씨 정보에 접근할 수 없습니다. 번역을 도와드릴 수 있습니다!",
                    "전체 구현에서는 날씨 API에 연결할 수 있습니다. 지금은 번역 서비스에 집중하고 있습니다."
                ],
                "default": [
                    "'{text}'라고 말씀하셨군요. 이것에 대해 어떻게 도와드릴까요?",
                    "저는 AI 어시스턴트입니다. 전체 구현에서는 더 지능적인 응답을 위해 GGUF 모델을 사용할 것입니다.",
                    "메시지 감사합니다. 오늘 어떻게 도와드릴까요?"
                ]
            }
        }
        
        logger.info("AI assistant initialized")
    
    def set_language(self, language_code):
        """
        Set the language for AI assistant responses
        
        Args:
            language_code: The language code (e.g., 'en', 'tl', 'ko')
        """
        if language_code in self.sample_responses:
            self.language = language_code
            logger.info(f"AI Assistant language set to: {language_code}")
        else:
            self.language = 'en'
            logger.warning(f"Unsupported language: {language_code}, falling back to English")
    
    def process(self, text, language=None):
        """
        Process text input with the AI assistant
        
        For Raspberry Pi with GGUF models, this code uses a local LLM.
        
        Args:
            text: The text input to process
            language: Override the assistant's language (optional)

        Returns:
            The AI assistant's response
        """
        # Load the model if not already loaded
        if not self.llm_model:
            try:
                from llama_cpp import Llama
                with self.llm_lock:  # Thread safety for model loading
                    if not self.llm_model:  # Double-check after acquiring lock
                        logger.info(f"Loading LLM model from {GGUF_MODEL_PATH}...")
                        # Check if model exists
                        if not os.path.exists(GGUF_MODEL_PATH):
                            raise FileNotFoundError(f"Model file not found: {GGUF_MODEL_PATH}")
                        
                        # Load the model with appropriate parameters for Raspberry Pi
                        self.llm_model = Llama(
                            model_path=GGUF_MODEL_PATH,
                            n_ctx=512,  # Context window size
                            n_threads=4,  # Number of CPU threads to use
                            n_batch=128   # Batch size for prompt processing
                        )
                        logger.info("LLM model loaded successfully")
            except ImportError:
                logger.error("llama-cpp-python package not installed. Install with: pip install llama-cpp-python")
                raise Exception("LLM package not installed")
            except Exception as e:
                logger.error(f"Error loading LLM model: {str(e)}")
                raise Exception(f"Could not load LLM model: {str(e)}")
        
        # Process with the model
        try:
            with self.llm_lock:  # Thread safety for inference
                # Create a prompt that instructs the model
                system_prompt = "You are a helpful AI assistant that responds in a friendly and concise manner."
                prompt = f"{system_prompt}\n\nUser: {text}\n\nAssistant:"
                
                # Run inference with the model
                result = self.llm_model.create_completion(
                    prompt,
                    max_tokens=100,
                    temperature=0.7,
                    top_p=0.95,
                    stop=["User:", "\n\n"]
                )
                
                # Extract and return the generated text
                response = result['choices'][0]['text'].strip()
                logger.info(f"LLM generated response for prompt: '{text}'")
                return response
        except Exception as e:
            logger.error(f"Error generating LLM response: {str(e)}")
            # Fall back to sample responses
            logger.info("Falling back to sample responses")
        
        # Use provided language or default to the assistant's set language
        lang = language if language else self.language
        
        # Fallback to English if language is not supported
        if lang not in self.sample_responses:
            lang = 'en'
        
        # Convert to lowercase for matching
        text_lower = text.lower()
        
        # Check for keyword matches in our sample responses
        for keyword, responses in self.sample_responses[lang].items():
            if keyword != "default" and keyword in text_lower:
                selected_response = random.choice(responses)
                logger.info(f"AI Assistant responding to keyword '{keyword}' in {lang}")
                return selected_response
        
        # Default responses if no keyword match
        default_responses = self.sample_responses[lang]["default"]
        selected_response = random.choice(default_responses)
        
        # Replace {text} placeholder if present
        if "{text}" in selected_response:
            selected_response = selected_response.replace("{text}", text)
        
        logger.info(f"AI Assistant using default response in {lang}")
        return selected_response
