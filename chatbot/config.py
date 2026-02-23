# Configuration file for Document Chatbot
import os

class Config:
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = True
    
    # Upload settings
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'pdf', 'txt', 'docx', 'xlsx', 'xls'}
    
    # Server settings
    HOST = '0.0.0.0'
    PORT = 5000
    
    # Frontend settings
    FRONTEND_DIR = os.path.join(os.path.dirname(__file__), 'src', 'frontend')
    STATIC_FOLDER = os.path.join(FRONTEND_DIR)
