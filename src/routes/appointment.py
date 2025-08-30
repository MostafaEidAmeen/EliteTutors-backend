from flask import Blueprint, request, jsonify
from datetime import datetime, date, time
import json
from src.models.user import db
from src.models.appointment import Appointment
from src.models.teacher import Teacher
from src.models.student import Student
from src.routes.auth import verify_token

appointment_bp = Blueprint('appointment', __name__)

@appointment_bp.route('/appointments', methods=['POST'])
def create_appointment():
    """Create a new appointment"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Only students can create appointments
        if payload['user_type'] != 'student':
            return jsonify({'error': 'Only students can book appointments'}), 403
        
        student_id = payload['user_id']
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['teacher_id', 'subject', 'scheduled_date', 'scheduled_time', 'timezone']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if teacher exists and is approved
        teacher = Teacher.query.get(data['teacher_id'])
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        if teacher.status != 'approved':
            return jsonify({'error': 'Teacher is not available for booking'}), 400
        
        # Parse date and time
        try:
            scheduled_date = datetime.strptime(data['scheduled_date'], '%Y-%m-%d').date()
            scheduled_time = datetime.strptime(data['scheduled_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'error': 'Invalid date or time format'}), 400
        
        # Check if the appointment time is in the future
        appointment_datetime = datetime.combine(scheduled_date, scheduled_time)
        if appointment_datetime <= datetime.now():
            return jsonify({'error': 'Appointment must be scheduled for a future time'}), 400
        
        # Calculate total cost
        duration_minutes = data.get('duration_minutes', 60)
        hourly_rate = teacher.hourly_rate or 0
        total_cost = (hourly_rate * duration_minutes) / 60
        
        # Create appointment
        appointment = Appointment(
            student_id=student_id,
            teacher_id=data['teacher_id'],
            subject=data['subject'],
            title=data.get('title'),
            description=data.get('description'),
            scheduled_date=scheduled_date,
            scheduled_time=scheduled_time,
            duration_minutes=duration_minutes,
            timezone=data['timezone'],
            hourly_rate=hourly_rate,
            total_cost=total_cost,
            meeting_platform=data.get('meeting_platform', 'whatsapp')
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment created successfully',
            'appointment': appointment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@appointment_bp.route('/appointments', methods=['GET'])
def get_appointments():
    """Get appointments for the current user"""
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
        
        # Get query parameters
        status = request.args.get('status')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        # Build query based on user type
        if user_type == 'student':
            query = Appointment.query.filter_by(student_id=user_id)
        elif user_type == 'teacher':
            query = Appointment.query.filter_by(teacher_id=user_id)
        else:
            return jsonify({'error': 'Invalid user type'}), 400
        
        if status:
            query = query.filter_by(status=status)
        
        # Order by scheduled date and time
        query = query.order_by(Appointment.scheduled_date.desc(), Appointment.scheduled_time.desc())
        
        # Paginate results
        appointments = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        # Include related user information
        appointment_list = []
        for appointment in appointments.items:
            appointment_dict = appointment.to_dict()
            
            # Add teacher info for students, student info for teachers
            if user_type == 'student':
                teacher = Teacher.query.get(appointment.teacher_id)
                appointment_dict['teacher'] = {
                    'id': teacher.id,
                    'full_name': teacher.full_name,
                    'profile_image': teacher.profile_image
                } if teacher else None
            else:
                student = Student.query.get(appointment.student_id)
                appointment_dict['student'] = {
                    'id': student.id,
                    'full_name': student.full_name,
                    'profile_image': student.profile_image
                } if student else None
            
            appointment_list.append(appointment_dict)
        
        return jsonify({
            'appointments': appointment_list,
            'total': appointments.total,
            'pages': appointments.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@appointment_bp.route('/appointments/<int:appointment_id>', methods=['GET'])
def get_appointment(appointment_id):
    """Get a specific appointment"""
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
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        # Check if user has access to this appointment
        if (user_type == 'student' and appointment.student_id != user_id) or \
           (user_type == 'teacher' and appointment.teacher_id != user_id):
            return jsonify({'error': 'Unauthorized'}), 403
        
        appointment_dict = appointment.to_dict()
        
        # Add related user information
        teacher = Teacher.query.get(appointment.teacher_id)
        student = Student.query.get(appointment.student_id)
        
        appointment_dict['teacher'] = teacher.to_dict() if teacher else None
        appointment_dict['student'] = student.to_dict() if student else None
        
        return jsonify({'appointment': appointment_dict}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@appointment_bp.route('/appointments/<int:appointment_id>', methods=['PUT'])
def update_appointment(appointment_id):
    """Update appointment status or details"""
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
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        # Check if user has access to this appointment
        if (user_type == 'student' and appointment.student_id != user_id) or \
           (user_type == 'teacher' and appointment.teacher_id != user_id):
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        # Handle status updates
        if 'status' in data:
            new_status = data['status']
            
            if new_status == 'confirmed' and user_type == 'teacher':
                appointment.status = 'confirmed'
                appointment.confirmed_at = datetime.utcnow()
            elif new_status == 'cancelled':
                appointment.status = 'cancelled'
                appointment.cancelled_at = datetime.utcnow()
                appointment.cancelled_by = user_type
                appointment.cancellation_reason = data.get('cancellation_reason')
            elif new_status == 'completed' and user_type == 'teacher':
                appointment.status = 'completed'
                appointment.completed_at = datetime.utcnow()
        
        # Handle other updates
        updatable_fields = ['meeting_link', 'meeting_notes', 'student_rating', 'student_feedback', 'teacher_feedback']
        for field in updatable_fields:
            if field in data:
                setattr(appointment, field, data[field])
        
        appointment.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment updated successfully',
            'appointment': appointment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@appointment_bp.route('/appointments/<int:appointment_id>/cancel', methods=['POST'])
def cancel_appointment(appointment_id):
    """Cancel an appointment"""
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
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        # Check if user has access to this appointment
        if (user_type == 'student' and appointment.student_id != user_id) or \
           (user_type == 'teacher' and appointment.teacher_id != user_id):
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Check if appointment can be cancelled
        if appointment.status in ['cancelled', 'completed']:
            return jsonify({'error': 'Appointment cannot be cancelled'}), 400
        
        data = request.get_json()
        
        appointment.status = 'cancelled'
        appointment.cancelled_at = datetime.utcnow()
        appointment.cancelled_by = user_type
        appointment.cancellation_reason = data.get('reason', 'No reason provided')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment cancelled successfully',
            'appointment': appointment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

