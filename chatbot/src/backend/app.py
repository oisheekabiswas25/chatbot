"""Main Flask application for Document Chatbot"""
from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
import os
import sys

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from config import Config

# Create Flask app
app = Flask(__name__, 
            static_folder=Config.STATIC_FOLDER,
            static_url_path='')
app.config.from_object(Config)

# Enable CORS
CORS(app)

# Register blueprints
from src.backend.routes.chat import chat_bp
app.register_blueprint(chat_bp)


@app.route('/')
def index():
    """Serve the main page"""
    return send_from_directory(Config.STATIC_FOLDER, 'index.html')


@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Document Chatbot is running',
        'version': '1.0.0'
    }), 200


if __name__ == '__main__':
    # Create upload folder if it doesn't exist
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    
    # Run the app
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
