from datetime import datetime
from src.models.user import db

class Message(db.Model):
    __tablename__ = 'messages'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Participants
    sender_id = db.Column(db.Integer, nullable=False)  # Can be student or teacher ID
    receiver_id = db.Column(db.Integer, nullable=False)  # Can be student or teacher ID
    sender_type = db.Column(db.String(20), nullable=False)  # 'student' or 'teacher'
    receiver_type = db.Column(db.String(20), nullable=False)  # 'student' or 'teacher'
    
    # Message content
    subject = db.Column(db.String(200), nullable=True)
    content = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='text')  # text, image, file, system
    
    # File attachments
    attachment_url = db.Column(db.String(500), nullable=True)
    attachment_name = db.Column(db.String(255), nullable=True)
    attachment_size = db.Column(db.Integer, nullable=True)  # in bytes
    attachment_type = db.Column(db.String(50), nullable=True)  # mime type
    
    # Message status
    is_read = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime, nullable=True)
    is_deleted_by_sender = db.Column(db.Boolean, default=False)
    is_deleted_by_receiver = db.Column(db.Boolean, default=False)
    
    # Related appointment (optional)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.id'), nullable=True)
    
    # Priority and flags
    priority = db.Column(db.String(20), default='normal')  # low, normal, high, urgent
    is_system_message = db.Column(db.Boolean, default=False)
    requires_response = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    appointment = db.relationship('Appointment', backref='messages', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'sender_id': self.sender_id,
            'receiver_id': self.receiver_id,
            'sender_type': self.sender_type,
            'receiver_type': self.receiver_type,
            'subject': self.subject,
            'content': self.content,
            'message_type': self.message_type,
            'attachment_url': self.attachment_url,
            'attachment_name': self.attachment_name,
            'attachment_size': self.attachment_size,
            'attachment_type': self.attachment_type,
            'is_read': self.is_read,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'is_deleted_by_sender': self.is_deleted_by_sender,
            'is_deleted_by_receiver': self.is_deleted_by_receiver,
            'appointment_id': self.appointment_id,
            'priority': self.priority,
            'is_system_message': self.is_system_message,
            'requires_response': self.requires_response,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def mark_as_read(self):
        """Mark message as read"""
        self.is_read = True
        self.read_at = datetime.utcnow()
        db.session.commit()
    
    def delete_for_user(self, user_id, user_type):
        """Soft delete message for a specific user"""
        if self.sender_id == user_id and self.sender_type == user_type:
            self.is_deleted_by_sender = True
        elif self.receiver_id == user_id and self.receiver_type == user_type:
            self.is_deleted_by_receiver = True
        db.session.commit()
    
    def __repr__(self):
        return f'<Message {self.id}: {self.sender_type}({self.sender_id}) -> {self.receiver_type}({self.receiver_id})>'

