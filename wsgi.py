"""
WSGI Entry Point for Production Deployment
Use with Gunicorn, uWSGI, or other WSGI servers
"""
import os
import sys

# Add the application directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Import and create Flask app
from backend.app import create_app

# Create application instance
app = create_app(config_name=os.getenv('FLASK_ENV', 'production'))

if __name__ == '__main__':
    # For testing with built-in server (not for production)
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False
    )
