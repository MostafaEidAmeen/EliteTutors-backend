from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from src.models.user import db

class Student(db.Model):
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Authentication fields
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_verified = db.Column(db.Boolean, default=False)
    verification_token = db.Column(db.String(255), nullable=True)
    
    # Personal information
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    country = db.Column(db.String(50), nullable=False)
    city = db.Column(db.String(50), nullable=True)
    date_of_birth = db.Column(db.Date, nullable=True)
    gender = db.Column(db.String(10), nullable=True)
    
    # Educational information
    educational_level = db.Column(db.String(50), nullable=False)
    subjects_of_interest = db.Column(db.Text, nullable=True)  # JSON string
    preferred_language = db.Column(db.String(20), default='en')
    school_name = db.Column(db.String(100), nullable=True)
    grade = db.Column(db.String(20), nullable=True)
    
    # Profile information
    profile_image = db.Column(db.String(255), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    
    # Parent/Guardian information (for minors)
    parent_name = db.Column(db.String(100), nullable=True)
    parent_phone = db.Column(db.String(20), nullable=True)
    parent_email = db.Column(db.String(120), nullable=True)
    
    # Preferences
    timezone = db.Column(db.String(50), nullable=True)
    preferred_session_duration = db.Column(db.Integer, nullable=True)  # in minutes
    
    # Statistics
    total_sessions = db.Column(db.Integer, default=0)
    total_teachers = db.Column(db.Integer, default=0)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    
    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'full_name': self.full_name,
            'phone': self.phone,
            'country': self.country,
            'city': self.city,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'gender': self.gender,
            'educational_level': self.educational_level,
            'subjects_of_interest': self.subjects_of_interest,
            'preferred_language': self.preferred_language,
            'school_name': self.school_name,
            'grade': self.grade,
            'profile_image': self.profile_image,
            'bio': self.bio,
            'parent_name': self.parent_name,
            'parent_phone': self.parent_phone,
            'parent_email': self.parent_email,
            'timezone': self.timezone,
            'preferred_session_duration': self.preferred_session_duration,
            'total_sessions': self.total_sessions,
            'total_teachers': self.total_teachers,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def __repr__(self):
        return f'<Student {self.full_name}>'

