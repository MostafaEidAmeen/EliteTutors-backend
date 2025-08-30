from flask import Blueprint, request, jsonify
from src.models.student import Student
from src.models.user import db
import json

student_bp = Blueprint('student', __name__)

@student_bp.route('/students', methods=['GET'])
def get_students():
    """Get all students"""
    try:
        students = Student.query.all()
        return jsonify([student.to_dict() for student in students]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@student_bp.route('/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """Get a specific student by ID"""
    try:
        student = Student.query.get_or_404(student_id)
        return jsonify(student.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@student_bp.route('/students', methods=['POST'])
def create_student():
    """Create a new student"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'email', 'country', 'educational_level']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Check if email already exists
        existing_student = Student.query.filter_by(email=data['email']).first()
        if existing_student:
            return jsonify({'error': 'Email already exists'}), 400
        
        # Convert subjects list to JSON string if provided
        subjects_of_interest = None
        if 'subjects_of_interest' in data and data['subjects_of_interest']:
            subjects_of_interest = json.dumps(data['subjects_of_interest'])
        
        # Create new student
        student = Student(
            name=data['name'],
            email=data['email'],
            phone=data.get('phone'),
            country=data['country'],
            educational_level=data['educational_level'],
            subjects_of_interest=subjects_of_interest,
            preferred_language=data.get('preferred_language', 'English')
        )
        
        db.session.add(student)
        db.session.commit()
        
        return jsonify(student.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@student_bp.route('/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    """Update an existing student"""
    try:
        student = Student.query.get_or_404(student_id)
        data = request.get_json()
        
        # Update fields if provided
        if 'name' in data:
            student.name = data['name']
        if 'email' in data:
            # Check if new email already exists (excluding current student)
            existing_student = Student.query.filter(Student.email == data['email'], Student.id != student_id).first()
            if existing_student:
                return jsonify({'error': 'Email already exists'}), 400
            student.email = data['email']
        if 'phone' in data:
            student.phone = data['phone']
        if 'country' in data:
            student.country = data['country']
        if 'educational_level' in data:
            student.educational_level = data['educational_level']
        if 'subjects_of_interest' in data:
            student.subjects_of_interest = json.dumps(data['subjects_of_interest']) if data['subjects_of_interest'] else None
        if 'preferred_language' in data:
            student.preferred_language = data['preferred_language']
        
        db.session.commit()
        
        return jsonify(student.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@student_bp.route('/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete a student"""
    try:
        student = Student.query.get_or_404(student_id)
        db.session.delete(student)
        db.session.commit()
        
        return jsonify({'message': 'Student deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

