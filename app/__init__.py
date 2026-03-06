from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_cors import CORS
import sys
import os
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import Config
from app.models import db, User, TextHistory
from app.nlp_processor import NLPProcessor
from app.text_humanizer import TextHumanizer
from functools import wraps

def create_app():
    """Create Flask application"""
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    CORS(app)
    
    # Create tables (with error handling for serverless environments)
    # Skip database creation if DATABASE_URL is not properly set
    if Config.SQLALCHEMY_DATABASE_URI and 'sqlite' not in Config.SQLALCHEMY_DATABASE_URI.lower():
        with app.app_context():
            try:
                db.create_all()
            except Exception as e:
                print(f"Database initialization warning: {e}")
    
    # Initialize processors with error handling
    try:
        nlp = NLPProcessor()
    except Exception as e:
        print(f"NLP processor initialization warning: {e}")
        nlp = None
    
    try:
        humanizer = TextHumanizer(api_key=Config.OPENAI_API_KEY)
    except Exception as e:
        print(f"Text humanizer initialization warning: {e}")
        humanizer = None
    
    # Routes
    
    @app.route('/')
    def index():
        """Main page"""
        return render_template('index.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """Login page"""
        if request.method == 'GET':
            return render_template('login.html')
        
        try:
            email = request.form.get('email')
            password = request.form.get('password')
            
            if not email or not password:
                return render_template('login.html', error='Please fill in all fields')
            
            user = User.query.filter_by(email=email).first()
            
            if user and user.check_password(password):
                session['user_id'] = user.id
                session['username'] = user.username
                user.last_login = datetime.utcnow()
                db.session.commit()
                return redirect(url_for('index'))
            else:
                return render_template('login.html', error='Invalid email or password')
        
        except Exception as e:
            return render_template('login.html', error=f'An error occurred: {str(e)}')
    
    @app.route('/signup', methods=['GET', 'POST'])
    def signup():
        """Signup page"""
        if request.method == 'GET':
            return render_template('signup.html')
        
        try:
            first_name = request.form.get('first_name')
            last_name = request.form.get('last_name')
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            confirm_password = request.form.get('confirm_password')
            
            # Validation
            if not all([first_name, last_name, username, email, password, confirm_password]):
                return render_template('signup.html', error='Please fill in all fields')
            
            if password != confirm_password:
                return render_template('signup.html', error='Passwords do not match')
            
            if len(password) < 8:
                return render_template('signup.html', error='Password must be at least 8 characters long')
            
            # Check if user already exists
            if User.query.filter_by(email=email).first():
                return render_template('signup.html', error='Email already registered')
            
            if User.query.filter_by(username=username).first():
                return render_template('signup.html', error='Username already taken')
            
            # Create new user
            new_user = User(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name
            )
            new_user.set_password(password)
            
            db.session.add(new_user)
            db.session.commit()
            
            # Log the user in
            session['user_id'] = new_user.id
            session['username'] = new_user.username
            
            return redirect(url_for('index'))
        
        except Exception as e:
            return render_template('signup.html', error=f'An error occurred: {str(e)}')
    
    @app.route('/logout')
    def logout():
        """Logout user"""
        session.clear()
        return redirect(url_for('login'))
    
    @app.route('/forgot-password')
    def forgot_password():
        """Forgot password page (placeholder)"""
        return render_template('login.html', error='Password reset feature coming soon!')
    
    @app.route('/terms')
    def terms():
        """Terms of service page (placeholder)"""
        return '<h1>Terms of Service</h1><p>Terms coming soon...</p>'
    
    @app.route('/privacy')
    def privacy():
        """Privacy policy page (placeholder)"""
        return '<h1>Privacy Policy</h1><p>Privacy policy coming soon...</p>'

    
    @app.route('/api/humanize', methods=['POST'])
    def humanize_text():
        """Humanize text"""
        try:
            # Check if processors are available
            if not humanizer:
                return jsonify({'error': 'Humanizer service is unavailable'}), 503
            
            data = request.json
            text = data.get('text', '')
            tone = data.get('tone', 'professional')
            use_openai = data.get('use_openai', False)
            
            if not text or len(text.strip()) == 0:
                return jsonify({'error': 'Text cannot be empty'}), 400
            
            # Detect language
            language = 'en'
            if nlp:
                try:
                    language = nlp.detect_language(text)
                except:
                    language = 'en'
            
            # Humanize
            if use_openai and Config.OPENAI_API_KEY:
                humanized_text = humanizer.use_openai_api(text, tone)
            else:
                humanized_text = humanizer.humanize(text, tone, language)
            
            # Calculate readability scores
            original_readability = 50.0
            new_readability = 50.0
            if nlp:
                try:
                    original_readability = nlp.calculate_readability_score(text)
                    new_readability = nlp.calculate_readability_score(humanized_text)
                except:
                    pass
            
            return jsonify({
                'success': True,
                'humanized_text': humanized_text,
                'original_readability': original_readability,
                'new_readability': new_readability,
                'tone': tone,
                'language': language
            })
        
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/history', methods=['GET'])
    def get_history():
        """Get user's text history"""
        try:
            user_id = session.get('user_id')
            if not user_id:
                return jsonify({'history': []})
            
            history = TextHistory.query.filter_by(user_id=user_id).order_by(
                TextHistory.created_at.desc()
            ).limit(20).all()
            
            return jsonify({
                'success': True,
                'history': [h.to_dict() for h in history]
            })
        
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/save-history', methods=['POST'])
    def save_history():
        """Save text to history"""
        try:
            data = request.json
            user_id = session.get('user_id')
            
            # Use logged-in user or create/use demo user
            if user_id:
                user = User.query.get(user_id)
            else:
                user = User.query.filter_by(username='demo_user').first()
                if not user:
                    # Create demo user with password
                    user = User(
                        username='demo_user', 
                        email='demo@example.com',
                        first_name='Demo',
                        last_name='User'
                    )
                    user.set_password('demo123456')
                    db.session.add(user)
                    db.session.commit()
            
            history = TextHistory(
                user_id=user.id,
                original_text=data.get('original_text', ''),
                humanized_text=data.get('humanized_text', ''),
                tone_selected=data.get('tone', ''),
                ai_score=None,
                readability_score=None,
                language=data.get('language', 'en')
            )
            
            db.session.add(history)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Saved to history'
            })
        
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/clear-history', methods=['POST'])
    def clear_history():
        """Clear user's history"""
        try:
            user = User.query.first()
            if user:
                TextHistory.query.filter_by(user_id=user.id).delete()
                db.session.commit()
            
            return jsonify({'success': True, 'message': 'History cleared'})
        
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/real-time-rewrite', methods=['POST'])
    def real_time_rewrite():
        """Real-time text rewriting"""
        try:
            if not humanizer:
                return jsonify({'error': 'Humanizer service is unavailable'}), 503
            
            data = request.json
            text = data.get('text', '')
            tone = data.get('tone', 'professional')
            
            rewritten = humanizer.real_time_rewrite(text, tone)
            
            return jsonify({
                'success': True,
                'rewritten_text': rewritten
            })
        
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404
    
    @app.errorhandler(500)
    def server_error(error):
        return jsonify({'error': 'Server error'}), 500
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
