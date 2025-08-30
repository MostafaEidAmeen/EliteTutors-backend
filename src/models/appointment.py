from datetime import datetime
from src.models.user import db

class Appointment(db.Model):
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign keys
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id'), nullable=False)
    
    # Appointment details
    subject = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(200), nullable=True)
    description = db.Column(db.Text, nullable=True)
    
    # Scheduling
    scheduled_date = db.Column(db.Date, nullable=False)
    scheduled_time = db.Column(db.Time, nullable=False)
    duration_minutes = db.Column(db.Integer, default=60)
    timezone = db.Column(db.String(50), nullable=False)
    
    # Status and management
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, cancelled, completed
    cancellation_reason = db.Column(db.Text, nullable=True)
    cancelled_by = db.Column(db.String(20), nullable=True)  # student, teacher, admin
    
    # Meeting details
    meeting_link = db.Column(db.String(500), nullable=True)
    meeting_platform = db.Column(db.String(50), nullable=True)  # zoom, google_meet, whatsapp, etc.
    meeting_notes = db.Column(db.Text, nullable=True)
    
    # Payment information
    hourly_rate = db.Column(db.Float, nullable=True)
    total_cost = db.Column(db.Float, nullable=True)
    payment_status = db.Column(db.String(20), default='pending')  # pending, paid, refunded
    payment_method = db.Column(db.String(50), nullable=True)
    
    # Feedback and rating
    student_rating = db.Column(db.Integer, nullable=True)  # 1-5 stars
    student_feedback = db.Column(db.Text, nullable=True)
    teacher_feedback = db.Column(db.Text, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    confirmed_at = db.Column(db.DateTime, nullable=True)
    cancelled_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # Reminders
    reminder_sent_24h = db.Column(db.Boolean, default=False)
    reminder_sent_1h = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'teacher_id': self.teacher_id,
            'subject': self.subject,
            'title': self.title,
            'description': self.description,
            'scheduled_date': self.scheduled_date.isoformat() if self.scheduled_date else None,
            'scheduled_time': self.scheduled_time.isoformat() if self.scheduled_time else None,
            'duration_minutes': self.duration_minutes,
            'timezone': self.timezone,
            'status': self.status,
            'cancellation_reason': self.cancellation_reason,
            'cancelled_by': self.cancelled_by,
            'meeting_link': self.meeting_link,
            'meeting_platform': self.meeting_platform,
            'meeting_notes': self.meeting_notes,
            'hourly_rate': self.hourly_rate,
            'total_cost': self.total_cost,
            'payment_status': self.payment_status,
            'payment_method': self.payment_method,
            'student_rating': self.student_rating,
            'student_feedback': self.student_feedback,
            'teacher_feedback': self.teacher_feedback,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'confirmed_at': self.confirmed_at.isoformat() if self.confirmed_at else None,
            'cancelled_at': self.cancelled_at.isoformat() if self.cancelled_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'reminder_sent_24h': self.reminder_sent_24h,
            'reminder_sent_1h': self.reminder_sent_1h
        }
    
    def __repr__(self):
        return f'<Appointment {self.id}: {self.subject} on {self.scheduled_date}>'

