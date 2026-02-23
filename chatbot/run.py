"""
Document Chatbot - Startup Script
A simple document Q&A chatbot without requiring external LLM APIs
"""
import os
import sys

def main():
    print("=" * 60)
    print("🤖 Document Chatbot - Starting Server")
    print("=" * 60)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    
    # Check if we're in the right directory
    if not os.path.exists('config.py'):
        print("❌ Error: config.py not found")
        print("   Please run this script from the chatbot directory")
        return False
    print("✅ Configuration found")
    
    # Try importing Flask
    try:
        import flask
        print(f"✅ Flask installed: {flask.__version__}")
    except ImportError:
        print("❌ Flask not installed")
        print("   Run: pip install -r requirements.txt")
        return False
    
    # Check if backend modules exist
    if not os.path.exists('src/backend/app.py'):
        print("❌ Error: Backend app not found")
        return False
    print("✅ Backend application found")
    
    print("\n" + "=" * 60)
    print("🚀 Starting Flask server...")
    print("=" * 60)
    print("📍 Server will be available at:")
    print("   - http://localhost:5000")
    print("   - http://127.0.0.1:5000")
    print("\n💡 Features:")
    print("   ✓ Upload PDF, DOCX, TXT, or Excel files")
    print("   ✓ Ask questions about your documents")
    print("   ✓ No API keys required!")
    print("\n⏹️  Press Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    # Add current directory to Python path and run
    sys.path.insert(0, os.getcwd())
    sys.path.insert(0, os.path.join(os.getcwd(), 'src', 'backend'))
    
    # Import and run the Flask app
    from src.backend.app import app
    app.run(host='0.0.0.0', port=5000, debug=True)
    
    return True

if __name__ == '__main__':
    try:
        success = main()
        if not success:
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n" + "=" * 60)
        print("👋 Server stopped")
        print("=" * 60)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
