from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import jwt
import secrets
import json
from src.models.user import db
from src.models.student import Student
from src.models.teacher import Teacher

auth_bp = Blueprint('auth', __name__)

# JWT Secret Key (in production, use environment variable)
JWT_SECRET_KEY = 'your-secret-key-here'

def generate_token(user_id, user_type):
    """Generate JWT token for user"""
    payload = {
        'user_id': user_id,
        'user_type': user_type,
        'exp': datetime.utcnow() + timedelta(days=7)  # Token expires in 7 days
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm='HS256')

def verify_token(token):
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

@auth_bp.route('/register/student', methods=['POST'])
def register_student():
    """Register a new student"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['full_name', 'email', 'password', 'country', 'educational_level']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if email already exists
        existing_student = Student.query.filter_by(email=data['email']).first()
        if existing_student:
            return jsonify({'error': 'Email already registered'}), 400
        
        # Create new student
        student = Student(
            full_name=data['full_name'],
            email=data['email'],
            phone=data.get('phone'),
            country=data['country'],
            city=data.get('city'),
            educational_level=data['educational_level'],
            subjects_of_interest=json.dumps(data.get('subjects_of_interest', [])),
            preferred_language=data.get('preferred_language', 'en'),
            school_name=data.get('school_name'),
            grade=data.get('grade'),
            parent_name=data.get('parent_name'),
            parent_phone=data.get('parent_phone'),
            parent_email=data.get('parent_email'),
            timezone=data.get('timezone'),
            verification_token=secrets.token_urlsafe(32)
        )
        
        student.set_password(data['password'])
        
        db.session.add(student)
        db.session.commit()
        
        # Generate token
        token = generate_token(student.id, 'student')
        
        return jsonify({
            'message': 'Student registered successfully',
            'token': token,
            'user': student.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/register/teacher', methods=['POST'])
def register_teacher():
    """Register a new teacher"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['full_name', 'email', 'password', 'country', 'subjects', 'education_levels']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if email already exists
        existing_teacher = Teacher.query.filter_by(email=data['email']).first()
        if existing_teacher:
            return jsonify({'error': 'Email already registered'}), 400
        
        # Create new teacher
        teacher = Teacher(
            full_name=data['full_name'],
            email=data['email'],
            phone=data.get('phone'),
            country=data['country'],
            city=data.get('city'),
            subjects=json.dumps(data['subjects']),
            education_levels=json.dumps(data['education_levels']),
            qualifications=json.dumps(data.get('qualifications', [])),
            experience_years=data.get('experience_years'),
            hourly_rate=data.get('hourly_rate'),
            bio=data.get('bio'),
            languages=json.dumps(data.get('languages', ['en'])),
            timezone=data.get('timezone'),
            verification_token=secrets.token_urlsafe(32)
        )
        
        teacher.set_password(data['password'])
        
        db.session.add(teacher)
        db.session.commit()
        
        # Generate token
        token = generate_token(teacher.id, 'teacher')
        
        return jsonify({
            'message': 'Teacher registered successfully',
            'token': token,
            'user': teacher.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login for both students and teachers"""
    try:
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        user_type = data.get('user_type', 'student')  # Default to student
        
        # Find user based on type
        if user_type == 'student':
            user = Student.query.filter_by(email=data['email']).first()
        elif user_type == 'teacher':
            user = Teacher.query.filter_by(email=data['email']).first()
        else:
            return jsonify({'error': 'Invalid user type'}), 400
        
        if not user or not user.check_password(data['password']):
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Generate token
        token = generate_token(user.id, user_type)
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': user.to_dict(),
            'user_type': user_type
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout user (client-side token removal)"""
    return jsonify({'message': 'Logout successful'}), 200

@auth_bp.route('/profile', methods=['GET'])
def get_profile():
    """Get current user profile"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        user_id = payload['user_id']
        user_type = payload['user_type']
        
        # Get user based on type
        if user_type == 'student':
            user = Student.query.get(user_id)
        elif user_type == 'teacher':
            user = Teacher.query.get(user_id)
        else:
            return jsonify({'error': 'Invalid user type'}), 400
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'user': user.to_dict(),
            'user_type': user_type
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile', methods=['PUT'])
def update_profile():
    """Update current user profile"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        user_id = payload['user_id']
        user_type = payload['user_type']
        data = request.get_json()
        
        # Get user based on type
        if user_type == 'student':
            user = Student.query.get(user_id)
        elif user_type == 'teacher':
            user = Teacher.query.get(user_id)
        else:
            return jsonify({'error': 'Invalid user type'}), 400
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Update allowed fields
        updatable_fields = {
            'student': ['full_name', 'phone', 'city', 'school_name', 'grade', 'bio', 'timezone', 'preferred_session_duration'],
            'teacher': ['full_name', 'phone', 'city', 'bio', 'hourly_rate', 'timezone', 'availability']
        }
        
        for field in updatable_fields[user_type]:
            if field in data:
                setattr(user, field, data[field])
        
        # Handle JSON fields
        if user_type == 'student' and 'subjects_of_interest' in data:
            user.subjects_of_interest = json.dumps(data['subjects_of_interest'])
        elif user_type == 'teacher':
            if 'subjects' in data:
                user.subjects = json.dumps(data['subjects'])
            if 'education_levels' in data:
                user.education_levels = json.dumps(data['education_levels'])
            if 'qualifications' in data:
                user.qualifications = json.dumps(data['qualifications'])
            if 'languages' in data:
                user.languages = json.dumps(data['languages'])
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

