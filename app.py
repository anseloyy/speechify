import os
import logging
import json
import time
import threading
import queue
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from services.speech_service import SpeechService
from services.translation_service import TranslationService
from services.ai_assistant import AIAssistant
from services.text_to_speech import TextToSpeech
from services.system_monitor import SystemMonitor
from utils.network_status import NetworkStatus
from config import SUPPORTED_LANGUAGES
from pi_diagnostic import PiDiagnostic
from services.multilingual_assistant import MultilingualAssistant
from services.hardware_control import init_hardware, get_hardware_control

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "speechify-secret-key")

# Initialize services
speech_service = SpeechService()
translation_service = TranslationService()
ai_assistant = AIAssistant()
tts_service = TextToSpeech()
system_monitor = SystemMonitor()
network_status = NetworkStatus()
hardware_control = init_hardware()

multilingual_assistant = MultilingualAssistant(translation_service, ai_assistant, tts_service)

logger = logging.getLogger(__name__)

# Create a global event queue for hardware events
hardware_event_queue = queue.Queue()

# Constants for file-based actions
ACTION_FILE = "hardware_actions.json"
PROCESSED_ACTIONS = set()  # Keep track of processed action IDs

@app.route('/')
def index():
    """Render the main application page"""
    return render_template('index.html', languages=SUPPORTED_LANGUAGES)

@app.route('/update_activity', methods=['POST'])
def update_activity():
    """Update user activity status for hardware control"""
    data = request.json
    is_active = data.get('is_active', False)
    
    try:
        # Get hardware control instance
        hw_control = get_hardware_control()
        
        # Update the last usage time if user is active
        if is_active and hw_control:
            hw_control.last_usage_time = datetime.now()
            logger.debug("User activity detected, updated last_usage_time")
        
        return jsonify({'status': 'success'})
    except Exception as e:
        logger.error(f"Error updating activity status: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.after_request
def add_header(response):
    """Add UTF-8 charset header to all responses"""
    if 'Content-Type' in response.headers and 'text/html' in response.headers['Content-Type']:
        response.headers['Content-Type'] = 'text/html; charset=utf-8'
    return response

@app.route('/multilingual_assistant', methods=['POST'])
def multilingual_assistant_route():
    """Complete workflow: Voice input → translation → AI processing → translation → output"""
    data = request.json
    text = data.get('text')
    source_language = data.get('source_language', 'en')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    is_online = network_status.is_online()
    
    try:
        # Process the text through the full multilingual workflow
        result = multilingual_assistant.process(text, source_language, is_online)
        
        # Return the complete result for the frontend to use
        return jsonify({
            'original_input': result['original_input'],
            'input_language': result['input_language'],
            'english_input': result['english_input'],
            'english_response': result['english_response'],
            'translated_response': result['translated_response'],
            'response_language': result['response_language'],
            'isOnline': is_online
        })
    except Exception as e:
        logger.error(f"Multilingual assistant error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/stt', methods=['POST'])
def speech_to_text():
    """Convert speech to text using Google STT or offline fallback"""
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio']
    source_language = request.form.get('source_language', 'en-US')
    
    is_online = network_status.is_online()
    
    try:
        text = speech_service.transcribe(audio_file, source_language, is_online)
        return jsonify({'text': text, 'isOnline': is_online})
    except Exception as e:
        logger.error(f"STT error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/translate', methods=['POST'])
def translate_text():
    """Translate text between supported languages"""
    data = request.json
    source_text = data.get('text')
    source_language = data.get('source_language', 'en')
    target_language = data.get('target_language', 'tl')
    
    if not source_text:
        return jsonify({'error': 'No text provided'}), 400
    
    is_online = network_status.is_online()
    
    try:
        translated_text = translation_service.translate(
            source_text, source_language, target_language, is_online
        )
        return jsonify({'translated_text': translated_text, 'isOnline': is_online})
    except Exception as e:
        logger.error(f"Translation error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/ai_assistant', methods=['POST'])
def ai_assistant_route():
    """Process text with AI assistant using the language-aware model"""
    data = request.json
    text = data.get('text')
    language = data.get('language', None)  # Optional language parameter
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    try:
        # Set the assistant's language if provided
        if language:
            ai_assistant.set_language(language)
            
        # Process the text with the AI assistant
        response = ai_assistant.process(text, language)
        return jsonify({'response': response})
    except Exception as e:
        logger.error(f"AI assistant error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/tts', methods=['POST'])
def text_to_speech():
    """Convert text to speech using Google TTS or offline fallback"""
    data = request.json
    text = data.get('text')
    language = data.get('language', 'en')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    is_online = network_status.is_online()
    
    try:
        audio_base64 = tts_service.synthesize(text, language, is_online)
        return jsonify({'audio': audio_base64, 'isOnline': is_online})
    except Exception as e:
        logger.error(f"TTS error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/announce', methods=['POST'])
def announce_change():
    """Announce language or mode changes"""
    data = request.json
    text = data.get('text')
    language = data.get('language', 'en')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400
    
    is_online = network_status.is_online()
    
    try:
        audio_base64 = tts_service.synthesize(text, language, is_online)
        
        # Put the greeting event in the queue for SSE clients
        hardware_event_queue.put({
            'type': 'greeting',
            'data': {
                'text': text,
                'language': language,
                'audio': audio_base64
            }
        })
        
        return jsonify({'audio': audio_base64})
    except Exception as e:
        logger.error(f"Announcement error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/system_status')
def system_status():
    """Get the current system resource usage"""
    try:
        status = system_monitor.get_status()
        status['isOnline'] = network_status.is_online()
        return jsonify(status)
    except Exception as e:
        logger.error(f"System status error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# REST API endpoint for hardware actions
@app.route('/hardware_action', methods=['POST'])
def hardware_action():
    """Handle hardware button presses through REST API"""
    data = request.json
    action = data.get('action')
    
    if not action:
        return jsonify({'error': 'No action specified'}), 400
    
    logger.info(f"Hardware action received: {action}")
    
    try:
        response_data = {}
        
        if action == 'source_language':
            # Source language button pressed
            logger.info("Source language button pressed")
            response_data = {'status': 'success', 'action': 'cycle_source_language'}
            
        elif action == 'target_language':
            # Target language button pressed
            logger.info("Target language button pressed")
            response_data = {'status': 'success', 'action': 'cycle_target_language'}
            
        elif action == 'microphone':
            # Microphone button pressed
            logger.info("Microphone button pressed")
            response_data = {'status': 'success', 'action': 'toggle_microphone'}
            
        elif action == 'mode':
            # Mode button pressed
            logger.info("Mode button pressed")
            response_data = {'status': 'success', 'action': 'toggle_mode'}
            
        else:
            return jsonify({'error': f'Unknown action: {action}'}), 400
        
        # Put the event in the queue for SSE clients
        hardware_event_queue.put({
            'type': 'action',
            'data': response_data
        })
            
        return jsonify(response_data)
            
    except Exception as e:
        logger.error(f"Hardware action error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# Stream hardware events to clients
@app.route('/hardware_events')
def hardware_events():
    """Stream hardware events to the client using SSE"""
    def generate():
        while True:
            try:
                # Try to get an event from the queue with a timeout
                event = hardware_event_queue.get(timeout=30)
                
                # Format the event as SSE
                event_type = event.get('type', 'action')
                event_data = json.dumps(event.get('data', {}))
                
                yield f"event: {event_type}\ndata: {event_data}\n\n"
                
            except queue.Empty:
                # Send a keep-alive message every 30 seconds
                yield "event: keepalive\ndata: {}\n\n"
                
            except Exception as e:
                logger.error(f"Error in hardware events stream: {str(e)}")
                yield f"event: error\ndata: {json.dumps({'error': str(e)})}\n\n"
                time.sleep(5)  # Prevent rapid reconnections on error
    
    return Response(stream_with_context(generate()), mimetype="text/event-stream")

# Get Pi mode status
@app.route('/pi_mode_status')
def pi_mode_status():
    """Get the current Raspberry Pi mode status"""
    is_pi_mode = os.environ.get('PI_MODE', 'false').lower() in ('true', '1', 't')
    return jsonify({'pi_mode': is_pi_mode})

@app.route('/diagnostics')
def diagnostic_page():
    """Render the diagnostic page"""
    return render_template('diagnostic.html')

@app.route('/run_diagnostic')
def run_diagnostic():
    """Run the Raspberry Pi diagnostic tool and stream results"""
    def generate():
        """Generate streaming results"""
        yield "event: start\ndata: Starting Raspberry Pi diagnostics...\n\n"
        
        # Create diagnostic instance
        diagnostic = PiDiagnostic()
        
        # Run system info check
        yield "event: progress\ndata: Checking system information...\n\n"
        system_info = diagnostic.check_system_info()
        yield f"event: result\ndata: {json.dumps({'section': 'system_info', 'data': system_info})}\n\n"
        
        # Run memory check
        yield "event: progress\ndata: Checking memory status...\n\n"
        memory = diagnostic.check_memory()
        yield f"event: result\ndata: {json.dumps({'section': 'memory', 'data': memory})}\n\n"
        
        # Run storage check
        yield "event: progress\ndata: Checking storage status...\n\n"
        storage = diagnostic.check_storage()
        yield f"event: result\ndata: {json.dumps({'section': 'storage', 'data': storage})}\n\n"
        
        # Run CPU check
        yield "event: progress\ndata: Checking CPU information...\n\n"
        cpu = diagnostic.check_cpu()
        yield f"event: result\ndata: {json.dumps({'section': 'cpu', 'data': cpu})}\n\n"
        
        # Run temperature check
        yield "event: progress\ndata: Checking system temperature...\n\n"
        temperature = diagnostic.check_temperature()
        yield f"event: result\ndata: {json.dumps({'section': 'temperature', 'data': temperature})}\n\n"
        
        # Run network check
        yield "event: progress\ndata: Checking network connectivity...\n\n"
        network = diagnostic.check_network()
        yield f"event: result\ndata: {json.dumps({'section': 'network', 'data': network})}\n\n"
        
        # Run audio check
        yield "event: progress\ndata: Checking audio devices...\n\n"
        audio = diagnostic.check_audio()
        yield f"event: result\ndata: {json.dumps({'section': 'audio', 'data': audio})}\n\n"
        
        # Run GPIO check
        yield "event: progress\ndata: Checking GPIO configuration...\n\n"
        gpio = diagnostic.check_gpio()
        yield f"event: result\ndata: {json.dumps({'section': 'gpio', 'data': gpio})}\n\n"
        
        # Run Docker check
        yield "event: progress\ndata: Checking Docker configuration...\n\n"
        docker = diagnostic.check_docker()
        yield f"event: result\ndata: {json.dumps({'section': 'docker', 'data': docker})}\n\n"
        
        # Run Python check
        yield "event: progress\ndata: Checking Python configuration...\n\n"
        python = diagnostic.check_python()
        yield f"event: result\ndata: {json.dumps({'section': 'python', 'data': python})}\n\n"
        
        # Run dependencies check
        yield "event: progress\ndata: Checking required dependencies...\n\n"
        dependencies = diagnostic.check_dependencies()
        yield f"event: result\ndata: {json.dumps({'section': 'dependencies', 'data': dependencies})}\n\n"
        
        # Generate overall status
        overall = diagnostic._generate_overall_status()
        
        # Save results to file
        diagnostic.save_results()
        
        yield f"event: complete\ndata: {json.dumps({'summary': overall})}\n\n"
    
    return Response(stream_with_context(generate()), mimetype="text/event-stream")

@app.route('/download_diagnostic')
def download_diagnostic():
    """Download the latest diagnostic results as JSON"""
    import glob
    import os
    from flask import send_file
    
    # Find the latest diagnostic file
    files = glob.glob('pi_diagnostic_*.json')
    if not files:
        return jsonify({'error': 'No diagnostic files found'}), 404
    
    # Sort by modification time (newest first)
    latest_file = max(files, key=os.path.getmtime)
    
    # Send the file for download
    return send_file(latest_file, as_attachment=True)

def check_for_hardware_actions():
    """Background thread to check for hardware actions in the action file"""
    global PROCESSED_ACTIONS
    
    while True:
        try:
            # Check if file exists
            if os.path.exists(ACTION_FILE):
                # Read actions
                try:
                    with open(ACTION_FILE, 'r') as f:
                        actions = json.load(f)
                except json.JSONDecodeError:
                    actions = []
                
                # Process actions not seen before
                new_actions = []
                for action in actions:
                    # Create a unique ID for this action
                    action_id = f"{action['action']}_{action['timestamp']}"
                    
                    if action_id not in PROCESSED_ACTIONS:
                        new_actions.append(action)
                        PROCESSED_ACTIONS.add(action_id)
                        
                        # Process the action
                        process_hardware_action(action)
                
                # Keep the processed set from growing too large
                if len(PROCESSED_ACTIONS) > 1000:
                    # Remove oldest actions (keep the most recent 500)
                    PROCESSED_ACTIONS = set(list(PROCESSED_ACTIONS)[-500:])
                
                # If we processed any actions, clear the file
                if new_actions:
                    with open(ACTION_FILE, 'w') as f:
                        json.dump([], f)
            
            # Sleep before checking again
            time.sleep(0.5)
            
        except Exception as e:
            logger.error(f"Error checking hardware actions: {e}")
            time.sleep(5)  # Sleep longer on error

def process_hardware_action(action_data):
    """Process a hardware action from the file"""
    action_type = action_data.get('action')
    logger.info(f"Processing hardware action: {action_type}")
    
    try:
        if action_type == 'source_language':
            # Put the event in the queue for SSE clients
            hardware_event_queue.put({
                'type': 'action',
                'data': {'status': 'success', 'action': 'cycle_source_language'}
            })
            
        elif action_type == 'target_language':
            hardware_event_queue.put({
                'type': 'action',
                'data': {'status': 'success', 'action': 'cycle_target_language'}
            })
            
        elif action_type == 'microphone':
            hardware_event_queue.put({
                'type': 'action',
                'data': {'status': 'success', 'action': 'toggle_microphone'}
            })
            
        elif action_type == 'mode':
            hardware_event_queue.put({
                'type': 'action',
                'data': {'status': 'success', 'action': 'toggle_mode'}
            })
            
        elif action_type == 'greeting':
            text = action_data.get('text', 'Hello!')
            language = action_data.get('language', 'en')
            
            # Synthesize speech for the greeting
            is_online = network_status.is_online()
            audio_base64 = tts_service.synthesize(text, language, is_online)
            
            # Put the greeting event in the queue for SSE clients
            hardware_event_queue.put({
                'type': 'greeting',
                'data': {
                    'text': text,
                    'language': language,
                    'audio': audio_base64
                }
            })
            
    except Exception as e:
        logger.error(f"Error processing hardware action: {e}")

# Start the background thread to check for hardware actions
hardware_action_thread = threading.Thread(target=check_for_hardware_actions, daemon=True)
hardware_action_thread.start()

if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('speechify.log')
        ]
    )
    
    # Start the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
