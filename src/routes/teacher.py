from flask import Blueprint, request, jsonify
import json
from src.models.user import db
from src.models.teacher import Teacher
from src.routes.auth import verify_token

teacher_bp = Blueprint('teacher', __name__)

@teacher_bp.route('/teachers', methods=['GET'])
def get_teachers():
    """Get all teachers with optional filtering"""
    try:
        # Get query parameters
        country = request.args.get('country')
        subject = request.args.get('subject')
        education_level = request.args.get('education_level')
        status = request.args.get('status', 'approved')  # Default to approved teachers
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # Build query
        query = Teacher.query.filter_by(status=status)
        
        if country:
            query = query.filter(Teacher.country == country)
        
        if subject:
            query = query.filter(Teacher.subjects.contains(subject))
        
        if education_level:
            query = query.filter(Teacher.education_levels.contains(education_level))
        
        # Paginate results
        teachers = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'teachers': [teacher.to_dict() for teacher in teachers.items],
            'total': teachers.total,
            'pages': teachers.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/teachers/<int:teacher_id>', methods=['GET'])
def get_teacher(teacher_id):
    """Get a specific teacher by ID"""
    try:
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        return jsonify({'teacher': teacher.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/teachers/<int:teacher_id>', methods=['PUT'])
def update_teacher(teacher_id):
    """Update teacher information (admin only)"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Check if user is teacher and updating their own profile, or admin
        user_id = payload['user_id']
        user_type = payload['user_type']
        
        if user_type == 'teacher' and user_id != teacher_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        updatable_fields = [
            'full_name', 'phone', 'city', 'bio', 'hourly_rate', 
            'timezone', 'experience_years', 'admin_description', 
            'admin_notes', 'status'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(teacher, field, data[field])
        
        # Handle JSON fields
        json_fields = ['subjects', 'education_levels', 'qualifications', 'languages', 'availability']
        for field in json_fields:
            if field in data:
                setattr(teacher, field, json.dumps(data[field]))
        
        db.session.commit()
        
        return jsonify({
            'message': 'Teacher updated successfully',
            'teacher': teacher.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/teachers/<int:teacher_id>/availability', methods=['GET'])
def get_teacher_availability(teacher_id):
    """Get teacher's availability schedule"""
    try:
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        availability = json.loads(teacher.availability) if teacher.availability else {}
        
        return jsonify({
            'teacher_id': teacher_id,
            'availability': availability,
            'timezone': teacher.timezone
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/teachers/<int:teacher_id>/availability', methods=['PUT'])
def update_teacher_availability(teacher_id):
    """Update teacher's availability schedule"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Check if user is the teacher
        user_id = payload['user_id']
        user_type = payload['user_type']
        
        if user_type != 'teacher' or user_id != teacher_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        data = request.get_json()
        
        if 'availability' in data:
            teacher.availability = json.dumps(data['availability'])
        
        if 'timezone' in data:
            teacher.timezone = data['timezone']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Availability updated successfully',
            'availability': json.loads(teacher.availability) if teacher.availability else {},
            'timezone': teacher.timezone
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/teachers/search', methods=['GET'])
def search_teachers():
    """Search teachers by name, subject, or other criteria"""
    try:
        query_text = request.args.get('q', '')
        country = request.args.get('country')
        min_rating = float(request.args.get('min_rating', 0))
        max_rate = float(request.args.get('max_rate', 1000))
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # Build search query
        query = Teacher.query.filter(Teacher.status == 'approved')
        
        if query_text:
            query = query.filter(
                db.or_(
                    Teacher.full_name.contains(query_text),
                    Teacher.subjects.contains(query_text),
                    Teacher.bio.contains(query_text)
                )
            )
        
        if country:
            query = query.filter(Teacher.country == country)
        
        if min_rating > 0:
            query = query.filter(Teacher.rating >= min_rating)
        
        if max_rate < 1000:
            query = query.filter(Teacher.hourly_rate <= max_rate)
        
        # Order by rating and total reviews
        query = query.order_by(Teacher.rating.desc(), Teacher.total_reviews.desc())
        
        # Paginate results
        teachers = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'teachers': [teacher.to_dict() for teacher in teachers.items],
            'total': teachers.total,
            'pages': teachers.pages,
            'current_page': page,
            'per_page': per_page,
            'query': query_text
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/teachers/<int:teacher_id>/stats', methods=['GET'])
def get_teacher_stats(teacher_id):
    """Get teacher statistics"""
    try:
        teacher = Teacher.query.get(teacher_id)
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        # Get appointment statistics
        from src.models.appointment import Appointment
        total_appointments = Appointment.query.filter_by(teacher_id=teacher_id).count()
        completed_appointments = Appointment.query.filter_by(
            teacher_id=teacher_id, 
            status='completed'
        ).count()
        
        # Calculate completion rate
        completion_rate = (completed_appointments / total_appointments * 100) if total_appointments > 0 else 0
        
        return jsonify({
            'teacher_id': teacher_id,
            'stats': {
                'total_appointments': total_appointments,
                'completed_appointments': completed_appointments,
                'completion_rate': round(completion_rate, 2),
                'total_students': teacher.total_students,
                'total_sessions': teacher.total_sessions,
                'rating': teacher.rating,
                'total_reviews': teacher.total_reviews
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

