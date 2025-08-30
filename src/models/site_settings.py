from datetime import datetime
from src.models.user import db

class SiteSettings(db.Model):
    __tablename__ = 'site_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Site branding
    site_name = db.Column(db.String(100), default='EliteTutors')
    site_tagline = db.Column(db.String(200), nullable=True)
    logo_url = db.Column(db.String(500), nullable=True)
    favicon_url = db.Column(db.String(500), nullable=True)
    
    # Colors and theme
    primary_color = db.Column(db.String(7), default='#3B82F6')  # Hex color
    secondary_color = db.Column(db.String(7), default='#10B981')
    accent_color = db.Column(db.String(7), default='#F59E0B')
    background_color = db.Column(db.String(7), default='#FFFFFF')
    text_color = db.Column(db.String(7), default='#1F2937')
    
    # Hero section
    hero_title = db.Column(db.String(200), default='Find the Best Tutors for You')
    hero_subtitle = db.Column(db.Text, nullable=True)
    hero_background_image = db.Column(db.String(500), nullable=True)
    hero_background_color = db.Column(db.String(7), nullable=True)
    
    # Contact information
    contact_email = db.Column(db.String(120), nullable=True)
    contact_phone = db.Column(db.String(20), nullable=True)
    contact_address = db.Column(db.Text, nullable=True)
    whatsapp_number = db.Column(db.String(20), nullable=True)
    
    # Social media links
    facebook_url = db.Column(db.String(500), nullable=True)
    twitter_url = db.Column(db.String(500), nullable=True)
    instagram_url = db.Column(db.String(500), nullable=True)
    linkedin_url = db.Column(db.String(500), nullable=True)
    
    # SEO settings
    meta_title = db.Column(db.String(200), nullable=True)
    meta_description = db.Column(db.Text, nullable=True)
    meta_keywords = db.Column(db.Text, nullable=True)
    
    # Features toggles
    enable_registration = db.Column(db.Boolean, default=True)
    enable_teacher_registration = db.Column(db.Boolean, default=True)
    enable_student_registration = db.Column(db.Boolean, default=True)
    enable_messaging = db.Column(db.Boolean, default=True)
    enable_appointments = db.Column(db.Boolean, default=True)
    enable_reviews = db.Column(db.Boolean, default=True)
    
    # Maintenance mode
    maintenance_mode = db.Column(db.Boolean, default=False)
    maintenance_message = db.Column(db.Text, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    updated_by = db.Column(db.Integer, nullable=True)  # Admin user ID
    
    def to_dict(self):
        return {
            'id': self.id,
            'site_name': self.site_name,
            'site_tagline': self.site_tagline,
            'logo_url': self.logo_url,
            'favicon_url': self.favicon_url,
            'primary_color': self.primary_color,
            'secondary_color': self.secondary_color,
            'accent_color': self.accent_color,
            'background_color': self.background_color,
            'text_color': self.text_color,
            'hero_title': self.hero_title,
            'hero_subtitle': self.hero_subtitle,
            'hero_background_image': self.hero_background_image,
            'hero_background_color': self.hero_background_color,
            'contact_email': self.contact_email,
            'contact_phone': self.contact_phone,
            'contact_address': self.contact_address,
            'whatsapp_number': self.whatsapp_number,
            'facebook_url': self.facebook_url,
            'twitter_url': self.twitter_url,
            'instagram_url': self.instagram_url,
            'linkedin_url': self.linkedin_url,
            'meta_title': self.meta_title,
            'meta_description': self.meta_description,
            'meta_keywords': self.meta_keywords,
            'enable_registration': self.enable_registration,
            'enable_teacher_registration': self.enable_teacher_registration,
            'enable_student_registration': self.enable_student_registration,
            'enable_messaging': self.enable_messaging,
            'enable_appointments': self.enable_appointments,
            'enable_reviews': self.enable_reviews,
            'maintenance_mode': self.maintenance_mode,
            'maintenance_message': self.maintenance_message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'updated_by': self.updated_by
        }
    
    @classmethod
    def get_settings(cls):
        """Get current site settings (create default if none exist)"""
        settings = cls.query.first()
        if not settings:
            settings = cls()
            db.session.add(settings)
            db.session.commit()
        return settings
    
    def __repr__(self):
        return f'<SiteSettings {self.site_name}>'

class Advertisement(db.Model):
    __tablename__ = 'advertisements'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Ad details
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    image_url = db.Column(db.String(500), nullable=False)
    link_url = db.Column(db.String(500), nullable=True)
    
    # Placement and display
    placement = db.Column(db.String(50), nullable=False)  # header, sidebar, footer, hero, etc.
    display_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    
    # Targeting
    target_audience = db.Column(db.String(50), nullable=True)  # students, teachers, all
    target_countries = db.Column(db.Text, nullable=True)  # JSON array of countries
    
    # Scheduling
    start_date = db.Column(db.DateTime, nullable=True)
    end_date = db.Column(db.DateTime, nullable=True)
    
    # Analytics
    view_count = db.Column(db.Integer, default=0)
    click_count = db.Column(db.Integer, default=0)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = db.Column(db.Integer, nullable=True)  # Admin user ID
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'image_url': self.image_url,
            'link_url': self.link_url,
            'placement': self.placement,
            'display_order': self.display_order,
            'is_active': self.is_active,
            'target_audience': self.target_audience,
            'target_countries': self.target_countries,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'view_count': self.view_count,
            'click_count': self.click_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'created_by': self.created_by
        }
    
    def is_visible_now(self):
        """Check if ad should be displayed now"""
        if not self.is_active:
            return False
        
        now = datetime.utcnow()
        
        if self.start_date and now < self.start_date:
            return False
        
        if self.end_date and now > self.end_date:
            return False
        
        return True
    
    def increment_view(self):
        """Increment view count"""
        self.view_count += 1
        db.session.commit()
    
    def increment_click(self):
        """Increment click count"""
        self.click_count += 1
        db.session.commit()
    
    def __repr__(self):
        return f'<Advertisement {self.title}>'

