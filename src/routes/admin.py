from flask import Blueprint, request, jsonify
from datetime import datetime
import json
import os
from werkzeug.utils import secure_filename
from src.models.user import db
from src.models.site_settings import SiteSettings, Advertisement
from src.models.teacher import Teacher
from src.models.student import Student
from src.routes.auth import verify_token

admin_bp = Blueprint('admin', __name__)

# File upload configuration
UPLOAD_FOLDER = 'src/static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'svg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_uploaded_file(file, folder='general'):
    """Save uploaded file and return URL"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to avoid conflicts
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        
        # Create upload directory if it doesn't exist
        upload_path = os.path.join(UPLOAD_FOLDER, folder)
        os.makedirs(upload_path, exist_ok=True)
        
        file_path = os.path.join(upload_path, filename)
        file.save(file_path)
        
        # Return relative URL
        return f'/static/uploads/{folder}/{filename}'
    return None

# Site Settings Routes
@admin_bp.route('/admin/settings', methods=['GET'])
def get_site_settings():
    """Get current site settings"""
    try:
        settings = SiteSettings.get_settings()
        return jsonify({'settings': settings.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/settings', methods=['PUT'])
def update_site_settings():
    """Update site settings"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # For now, allow any authenticated user to update settings
        # In production, add admin role check
        
        settings = SiteSettings.get_settings()
        data = request.get_json()
        
        # Update allowed fields
        updatable_fields = [
            'site_name', 'site_tagline', 'primary_color', 'secondary_color',
            'accent_color', 'background_color', 'text_color', 'hero_title',
            'hero_subtitle', 'hero_background_color', 'contact_email',
            'contact_phone', 'contact_address', 'whatsapp_number',
            'facebook_url', 'twitter_url', 'instagram_url', 'linkedin_url',
            'meta_title', 'meta_description', 'meta_keywords',
            'enable_registration', 'enable_teacher_registration',
            'enable_student_registration', 'enable_messaging',
            'enable_appointments', 'enable_reviews', 'maintenance_mode',
            'maintenance_message'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(settings, field, data[field])
        
        settings.updated_at = datetime.utcnow()
        settings.updated_by = payload['user_id']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Settings updated successfully',
            'settings': settings.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/upload/logo', methods=['POST'])
def upload_logo():
    """Upload site logo"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        if 'logo' not in request.files:
            return jsonify({'error': 'No logo file provided'}), 400
        
        file = request.files['logo']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        logo_url = save_uploaded_file(file, 'logos')
        if not logo_url:
            return jsonify({'error': 'Invalid file type'}), 400
        
        # Update site settings
        settings = SiteSettings.get_settings()
        settings.logo_url = logo_url
        settings.updated_at = datetime.utcnow()
        settings.updated_by = payload['user_id']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Logo uploaded successfully',
            'logo_url': logo_url
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/upload/hero-background', methods=['POST'])
def upload_hero_background():
    """Upload hero section background image"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        if 'background' not in request.files:
            return jsonify({'error': 'No background file provided'}), 400
        
        file = request.files['background']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        background_url = save_uploaded_file(file, 'backgrounds')
        if not background_url:
            return jsonify({'error': 'Invalid file type'}), 400
        
        # Update site settings
        settings = SiteSettings.get_settings()
        settings.hero_background_image = background_url
        settings.updated_at = datetime.utcnow()
        settings.updated_by = payload['user_id']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Hero background uploaded successfully',
            'background_url': background_url
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Advertisement Management Routes
@admin_bp.route('/admin/advertisements', methods=['GET'])
def get_advertisements():
    """Get all advertisements"""
    try:
        placement = request.args.get('placement')
        is_active = request.args.get('is_active')
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        
        query = Advertisement.query
        
        if placement:
            query = query.filter_by(placement=placement)
        
        if is_active is not None:
            query = query.filter_by(is_active=is_active.lower() == 'true')
        
        query = query.order_by(Advertisement.display_order, Advertisement.created_at.desc())
        
        advertisements = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'advertisements': [ad.to_dict() for ad in advertisements.items],
            'total': advertisements.total,
            'pages': advertisements.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/advertisements', methods=['POST'])
def create_advertisement():
    """Create a new advertisement"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        # Handle file upload
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        image_url = save_uploaded_file(file, 'advertisements')
        if not image_url:
            return jsonify({'error': 'Invalid file type'}), 400
        
        # Get form data
        title = request.form.get('title')
        description = request.form.get('description')
        link_url = request.form.get('link_url')
        placement = request.form.get('placement', 'sidebar')
        display_order = int(request.form.get('display_order', 0))
        target_audience = request.form.get('target_audience', 'all')
        target_countries = request.form.get('target_countries')
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        
        if not title:
            return jsonify({'error': 'Title is required'}), 400
        
        # Parse dates
        start_date_obj = None
        end_date_obj = None
        
        if start_date:
            try:
                start_date_obj = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            except ValueError:
                return jsonify({'error': 'Invalid start date format'}), 400
        
        if end_date:
            try:
                end_date_obj = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            except ValueError:
                return jsonify({'error': 'Invalid end date format'}), 400
        
        # Create advertisement
        advertisement = Advertisement(
            title=title,
            description=description,
            image_url=image_url,
            link_url=link_url,
            placement=placement,
            display_order=display_order,
            target_audience=target_audience,
            target_countries=target_countries,
            start_date=start_date_obj,
            end_date=end_date_obj,
            created_by=payload['user_id']
        )
        
        db.session.add(advertisement)
        db.session.commit()
        
        return jsonify({
            'message': 'Advertisement created successfully',
            'advertisement': advertisement.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/advertisements/<int:ad_id>', methods=['PUT'])
def update_advertisement(ad_id):
    """Update an advertisement"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        advertisement = Advertisement.query.get(ad_id)
        if not advertisement:
            return jsonify({'error': 'Advertisement not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        updatable_fields = [
            'title', 'description', 'link_url', 'placement',
            'display_order', 'is_active', 'target_audience',
            'target_countries', 'start_date', 'end_date'
        ]
        
        for field in updatable_fields:
            if field in data:
                if field in ['start_date', 'end_date'] and data[field]:
                    try:
                        setattr(advertisement, field, datetime.fromisoformat(data[field].replace('Z', '+00:00')))
                    except ValueError:
                        return jsonify({'error': f'Invalid {field} format'}), 400
                else:
                    setattr(advertisement, field, data[field])
        
        advertisement.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Advertisement updated successfully',
            'advertisement': advertisement.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/advertisements/<int:ad_id>', methods=['DELETE'])
def delete_advertisement(ad_id):
    """Delete an advertisement"""
    try:
        # Get token from Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization token required'}), 401
        
        token = auth_header.split(' ')[1]
        payload = verify_token(token)
        
        if not payload:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        advertisement = Advertisement.query.get(ad_id)
        if not advertisement:
            return jsonify({'error': 'Advertisement not found'}), 404
        
        # Delete the image file
        if advertisement.image_url and advertisement.image_url.startswith('/static/uploads/'):
            try:
                file_path = advertisement.image_url.replace('/static/', 'src/static/')
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception:
                pass  # Continue even if file deletion fails
        
        db.session.delete(advertisement)
        db.session.commit()
        
        return jsonify({'message': 'Advertisement deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Public routes for getting active advertisements
@admin_bp.route('/advertisements', methods=['GET'])
def get_public_advertisements():
    """Get active advertisements for public display"""
    try:
        placement = request.args.get('placement', 'all')
        
        query = Advertisement.query.filter_by(is_active=True)
        
        if placement != 'all':
            query = query.filter_by(placement=placement)
        
        # Filter by date
        now = datetime.utcnow()
        query = query.filter(
            db.or_(
                Advertisement.start_date.is_(None),
                Advertisement.start_date <= now
            )
        ).filter(
            db.or_(
                Advertisement.end_date.is_(None),
                Advertisement.end_date >= now
            )
        )
        
        query = query.order_by(Advertisement.display_order, Advertisement.created_at.desc())
        
        advertisements = query.all()
        
        # Increment view count for displayed ads
        for ad in advertisements:
            ad.increment_view()
        
        return jsonify({
            'advertisements': [ad.to_dict() for ad in advertisements]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/advertisements/<int:ad_id>/click', methods=['POST'])
def track_advertisement_click(ad_id):
    """Track advertisement click"""
    try:
        advertisement = Advertisement.query.get(ad_id)
        if not advertisement:
            return jsonify({'error': 'Advertisement not found'}), 404
        
        advertisement.increment_click()
        
        return jsonify({'message': 'Click tracked successfully'}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

