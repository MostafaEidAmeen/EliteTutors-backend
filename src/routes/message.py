from flask import Blueprint, request, jsonify
from datetime import datetime
import json
from src.models.user import db
from src.models.message import Message
from src.models.teacher import Teacher
from src.models.student import Student
from src.routes.auth import verify_token

message_bp = Blueprint('message', __name__)

@message_bp.route('/messages', methods=['POST'])
def send_message():
    """Send a new message"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        sender_id = payload['user_id']
        sender_type = payload['user_type']
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['receiver_id', 'receiver_type', 'content']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Validate receiver exists
        receiver_id = data['receiver_id']
        receiver_type = data['receiver_type']
        
        if receiver_type == 'student':
            receiver = Student.query.get(receiver_id)
        elif receiver_type == 'teacher':
            receiver = Teacher.query.get(receiver_id)
        else:
            return jsonify({'error': 'Invalid receiver type'}), 400
        
        if not receiver:
            return jsonify({'error': 'Receiver not found'}), 404
        
        # Create message
        message = Message(
            sender_id=sender_id,
            receiver_id=receiver_id,
            sender_type=sender_type,
            receiver_type=receiver_type,
            subject=data.get('subject'),
            content=data['content'],
            message_type=data.get('message_type', 'text'),
            appointment_id=data.get('appointment_id'),
            priority=data.get('priority', 'normal'),
            requires_response=data.get('requires_response', False)
        )
        
        db.session.add(message)
        db.session.commit()
        
        return jsonify({
            'message': 'Message sent successfully',
            'message_data': message.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@message_bp.route('/messages', methods=['GET'])
def get_messages():
    """Get messages for the current user"""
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
        conversation_with = request.args.get('conversation_with')  # user_id:user_type format
        message_type = request.args.get('type', 'all')  # all, sent, received
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        
        # Build query
        if conversation_with:
            # Get conversation between two users
            try:
                other_user_id, other_user_type = conversation_with.split(':')
                other_user_id = int(other_user_id)
            except ValueError:
                return jsonify({'error': 'Invalid conversation_with format'}), 400
            
            query = Message.query.filter(
                db.or_(
                    db.and_(
                        Message.sender_id == user_id,
                        Message.sender_type == user_type,
                        Message.receiver_id == other_user_id,
                        Message.receiver_type == other_user_type,
                        Message.is_deleted_by_sender == False
                    ),
                    db.and_(
                        Message.sender_id == other_user_id,
                        Message.sender_type == other_user_type,
                        Message.receiver_id == user_id,
                        Message.receiver_type == user_type,
                        Message.is_deleted_by_receiver == False
                    )
                )
            )
        else:
            # Get all messages for user
            if message_type == 'sent':
                query = Message.query.filter(
                    Message.sender_id == user_id,
                    Message.sender_type == user_type,
                    Message.is_deleted_by_sender == False
                )
            elif message_type == 'received':
                query = Message.query.filter(
                    Message.receiver_id == user_id,
                    Message.receiver_type == user_type,
                    Message.is_deleted_by_receiver == False
                )
            else:  # all
                query = Message.query.filter(
                    db.or_(
                        db.and_(
                            Message.sender_id == user_id,
                            Message.sender_type == user_type,
                            Message.is_deleted_by_sender == False
                        ),
                        db.and_(
                            Message.receiver_id == user_id,
                            Message.receiver_type == user_type,
                            Message.is_deleted_by_receiver == False
                        )
                    )
                )
        
        # Order by creation time (newest first)
        query = query.order_by(Message.created_at.desc())
        
        # Paginate results
        messages = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        # Include sender/receiver information
        message_list = []
        for message in messages.items:
            message_dict = message.to_dict()
            
            # Add sender info
            if message.sender_type == 'student':
                sender = Student.query.get(message.sender_id)
                message_dict['sender_info'] = {
                    'id': sender.id,
                    'full_name': sender.full_name,
                    'profile_image': sender.profile_image
                } if sender else None
            else:
                sender = Teacher.query.get(message.sender_id)
                message_dict['sender_info'] = {
                    'id': sender.id,
                    'full_name': sender.full_name,
                    'profile_image': sender.profile_image
                } if sender else None
            
            # Add receiver info
            if message.receiver_type == 'student':
                receiver = Student.query.get(message.receiver_id)
                message_dict['receiver_info'] = {
                    'id': receiver.id,
                    'full_name': receiver.full_name,
                    'profile_image': receiver.profile_image
                } if receiver else None
            else:
                receiver = Teacher.query.get(message.receiver_id)
                message_dict['receiver_info'] = {
                    'id': receiver.id,
                    'full_name': receiver.full_name,
                    'profile_image': receiver.profile_image
                } if receiver else None
            
            message_list.append(message_dict)
        
        return jsonify({
            'messages': message_list,
            'total': messages.total,
            'pages': messages.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@message_bp.route('/messages/<int:message_id>/read', methods=['POST'])
def mark_message_read(message_id):
    """Mark a message as read"""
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
        
        message = Message.query.get(message_id)
        if not message:
            return jsonify({'error': 'Message not found'}), 404
        
        # Check if user is the receiver
        if message.receiver_id != user_id or message.receiver_type != user_type:
            return jsonify({'error': 'Unauthorized'}), 403
        
        message.mark_as_read()
        
        return jsonify({'message': 'Message marked as read'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@message_bp.route('/messages/<int:message_id>', methods=['DELETE'])
def delete_message(message_id):
    """Delete a message (soft delete)"""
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
        
        message = Message.query.get(message_id)
        if not message:
            return jsonify({'error': 'Message not found'}), 404
        
        # Check if user has access to this message
        if not ((message.sender_id == user_id and message.sender_type == user_type) or 
                (message.receiver_id == user_id and message.receiver_type == user_type)):
            return jsonify({'error': 'Unauthorized'}), 403
        
        message.delete_for_user(user_id, user_type)
        
        return jsonify({'message': 'Message deleted successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@message_bp.route('/conversations', methods=['GET'])
def get_conversations():
    """Get list of conversations for the current user"""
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
        
        # Get unique conversations
        conversations = db.session.query(Message).filter(
            db.or_(
                db.and__(
                    Message.sender_id == user_id,
                    Message.sender_type == user_type,
                    Message.is_deleted_by_sender == False
                ),
                db.and__(
                    Message.receiver_id == user_id,
                    Message.receiver_type == user_type,
                    Message.is_deleted_by_receiver == False
                )
            )
        ).order_by(Message.created_at.desc()).all()
        
        # Group by conversation partner
        conversation_dict = {}
        for message in conversations:
            if message.sender_id == user_id and message.sender_type == user_type:
                partner_id = message.receiver_id
                partner_type = message.receiver_type
            else:
                partner_id = message.sender_id
                partner_type = message.sender_type
            
            partner_key = f"{partner_id}:{partner_type}"
            
            if partner_key not in conversation_dict:
                # Get partner info
                if partner_type == 'student':
                    partner = Student.query.get(partner_id)
                else:
                    partner = Teacher.query.get(partner_id)
                
                conversation_dict[partner_key] = {
                    'partner_id': partner_id,
                    'partner_type': partner_type,
                    'partner_info': {
                        'id': partner.id,
                        'full_name': partner.full_name,
                        'profile_image': partner.profile_image
                    } if partner else None,
                    'last_message': message.to_dict(),
                    'unread_count': 0
                }
            
            # Count unread messages
            if message.receiver_id == user_id and message.receiver_type == user_type and not message.is_read:
                conversation_dict[partner_key]['unread_count'] += 1
        
        conversations_list = list(conversation_dict.values())
        
        return jsonify({
            'conversations': conversations_list,
            'total': len(conversations_list)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

