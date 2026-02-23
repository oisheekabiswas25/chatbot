"""Chat routes for the document chatbot"""
from flask import Blueprint, request, jsonify
import os
import sys

# Add project root to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.backend.utils.document_processor import document_processor
from src.backend.utils.simple_qa import qa_handler
from config import Config

chat_bp = Blueprint('chat', __name__)


@chat_bp.route('/api/upload', methods=['POST'])
def upload_document():
    """Handle document upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not document_processor.allowed_file(file.filename, Config.ALLOWED_EXTENSIONS):
            return jsonify({
                'error': f'Invalid file type. Allowed: {", ".join(Config.ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Save file
        upload_folder = Config.UPLOAD_FOLDER
        os.makedirs(upload_folder, exist_ok=True)
        
        from werkzeug.utils import secure_filename
        filename = secure_filename(file.filename)
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)
        
        # Process document
        document = document_processor.process_document(filepath, filename)
        
        if document is None:
            return jsonify({'error': 'Failed to process document'}), 500
        
        # Check if text was extracted successfully
        text = document.get('text', '')
        if text.startswith('Error:'):
            return jsonify({
                'error': text,
                'filename': filename
            }), 500
        
        text_preview = text[:200] + '...' if len(text) > 200 else text
        
        return jsonify({
            'message': 'Document uploaded successfully',
            'filename': filename,
            'text_length': len(text),
            'preview': text_preview
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500


@chat_bp.route('/api/query', methods=['POST'])
def query_document():
    """Handle document query"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'No query provided'}), 400
        
        query = data['query']
        
        # Get current document text
        document_text = document_processor.get_current_document_text()
        
        # Generate response
        response = qa_handler.generate_response(query, document_text)
        
        return jsonify({
            'response': response,
            'query': query
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Query failed: {str(e)}'}), 500


@chat_bp.route('/api/clear', methods=['POST'])
def clear_documents():
    """Clear all uploaded documents"""
    try:
        document_processor.clear_documents()
        return jsonify({'message': 'Documents cleared successfully'}), 200
    except Exception as e:
        return jsonify({'error': f'Clear failed: {str(e)}'}), 500


@chat_bp.route('/api/status', methods=['GET'])
def get_status():
    """Get chatbot status"""
    try:
        has_document = document_processor.current_document is not None
        
        status = {
            'status': 'ready',
            'has_document': has_document,
            'document_count': len(document_processor.documents)
        }
        
        if has_document:
            doc = document_processor.current_document
            status['current_document'] = {
                'filename': doc.get('filename', ''),
                'text_length': len(doc.get('text', ''))
            }
        
        return jsonify(status), 200
    except Exception as e:
        return jsonify({'error': f'Status check failed: {str(e)}'}), 500
