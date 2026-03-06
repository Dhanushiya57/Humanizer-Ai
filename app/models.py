from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    """User model for storing user information"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    histories = db.relationship('TextHistory', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set the password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if the password matches"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class TextHistory(db.Model):
    """Model for storing text processing history"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    original_text = db.Column(db.Text, nullable=False)
    humanized_text = db.Column(db.Text)
    tone_selected = db.Column(db.String(50))
    ai_score = db.Column(db.Float)
    readability_score = db.Column(db.Float)
    language = db.Column(db.String(10), default='en')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<TextHistory {self.id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'original_text': self.original_text,
            'humanized_text': self.humanized_text,
            'tone_selected': self.tone_selected,
            'ai_score': self.ai_score,
            'readability_score': self.readability_score,
            'language': self.language,
            'created_at': self.created_at.isoformat()
        }
