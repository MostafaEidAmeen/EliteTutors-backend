from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from src.models.user import db

class Teacher(db.Model):
    __tablename__ = 'teachers'
    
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
    
    # Professional information
    subjects = db.Column(db.Text, nullable=False)  # JSON string of subjects
    education_levels = db.Column(db.Text, nullable=False)  # JSON string of levels
    qualifications = db.Column(db.Text, nullable=True)  # JSON string of qualifications
    experience_years = db.Column(db.Integer, nullable=True)
    hourly_rate = db.Column(db.Float, nullable=True)
    
    # Profile information
    bio = db.Column(db.Text, nullable=True)
    profile_image = db.Column(db.String(255), nullable=True)
    languages = db.Column(db.Text, nullable=True)  # JSON string of languages
    
    # Administrative information
    admin_description = db.Column(db.Text, nullable=True)
    admin_notes = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='pending')  # pending, approved, suspended
    
    # Availability
    availability = db.Column(db.Text, nullable=True)  # JSON string of availability
    timezone = db.Column(db.String(50), nullable=True)
    
    # Statistics
    rating = db.Column(db.Float, default=0.0)
    total_reviews = db.Column(db.Integer, default=0)
    total_students = db.Column(db.Integer, default=0)
    total_sessions = db.Column(db.Integer, default=0)
    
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
        """Convert teacher object to dictionary"""
        return {
            'id': self.id,
            'email': self.email,
            'full_name': self.full_name,
            'phone': self.phone,
            'country': self.country,
            'city': self.city,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'gender': self.gender,
            'subjects': self.subjects,
            'education_levels': self.education_levels,
            'qualifications': self.qualifications,
            'experience_years': self.experience_years,
            'hourly_rate': self.hourly_rate,
            'bio': self.bio,
            'profile_image': self.profile_image,
            'languages': self.languages,
            'admin_description': self.admin_description,
            'admin_notes': self.admin_notes,
            'status': self.status,
            'availability': self.availability,
            'timezone': self.timezone,
            'rating': self.rating,
            'total_reviews': self.total_reviews,
            'total_students': self.total_students,
            'total_sessions': self.total_sessions,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
    
    def __repr__(self):
        return f'<Teacher {self.full_name}>'

