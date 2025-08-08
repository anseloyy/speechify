import logging
import os
import platform
import argparse
from pathlib import Path
from app import app
from services.hardware_control import init_hardware

# Set up logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Check if running on Raspberry Pi (either from env var or by detecting ARM processor)
PI_MODE = os.environ.get('PI_MODE', 'false').lower() in ('true', '1', 't')
if not PI_MODE and platform.machine().startswith('arm'):
    logging.info("ARM processor detected. Setting PI_MODE=True automatically")
    PI_MODE = True
    os.environ['PI_MODE'] = 'true'

if __name__ == "__main__":
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Run the Speechify Flask application')
    parser.add_argument('--debug', action='store_true', help='Run in debug mode')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    parser.add_argument('--port', type=int, default=5000, help='Port to bind to')
    parser.add_argument('--no-ssl', action='store_true', help='Disable SSL')
    args = parser.parse_args()
    
    # Initialize hardware controls if in Pi mode
    if PI_MODE:
        logging.info("Starting in Raspberry Pi mode with hardware controls")
        init_hardware()
    else:
        logging.info("Starting in standard mode without hardware controls")
    
    # Check for SSL certificates in current directory or 'certs' subdirectory
    cert_paths = [
        Path('cert.pem'), 
        Path('key.pem'),
        Path('certs/cert.pem'),
        Path('certs/key.pem')
    ]
    has_certs = all([cert_paths[0].exists(), cert_paths[1].exists()]) or \
                all([cert_paths[2].exists(), cert_paths[3].exists()])
    
    cert_path = cert_paths[0] if cert_paths[0].exists() else cert_paths[2]
    key_path = cert_paths[1] if cert_paths[1].exists() else cert_paths[3]
    
    # Run the Flask app with or without SSL
    if args.no_ssl or not has_certs:
        if not has_certs:
            logging.warning("SSL certificates not found. Running without HTTPS.")
            logging.warning("Note: Microphone access will be restricted due to browser security policies.")
            logging.warning("Generate certificates with: openssl req -x509 -newkey rsa:4096 -nodes -out cert.pem -keyout key.pem -days 365")
        
        app.run(
            host=args.host,
            port=args.port,
            debug=args.debug,
            use_reloader=False,  # ? Prevent double GPIO initialization
            threaded=True
        )
    else:
        logging.info(f"Running with HTTPS using certificates: {cert_path}, {key_path}")
        app.run(
            host=args.host, 
            port=args.port, 
            debug=args.debug, 
            ssl_context=(str(cert_path), str(key_path)),
            use_reloader=False,  # ? Prevent double GPIO initialization
            threaded=True
        )
