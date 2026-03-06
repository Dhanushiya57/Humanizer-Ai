#!/usr/bin/env python
"""
Vercel Serverless API for AI Text Humanizer
This is the main entry point for Vercel deployments
"""

import sys
import os
from pathlib import Path

# Add parent directory to Python path for imports
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))

# Set environment for serverless
os.environ.setdefault('FLASK_ENV', 'production')

try:
    # Import Flask app
    from app import create_app
    
    # Create Flask application
    app = create_app()
    
    # Health check
    @app.route('/health')
    def health():
        return {'status': 'ok', 'message': 'AI Humanizer is running'}
    
except Exception as e:
    # Fallback app if initialization fails
    from flask import Flask, jsonify
    app = Flask(__name__)
    
    @app.route('/')
    def error():
        return jsonify({'error': f'Initialization error: {str(e)}'}), 500
    
    @app.route('/health')
    def health():
        return jsonify({'status': 'error', 'message': str(e)}), 500

# Export for Vercel
__all__ = ['app']
