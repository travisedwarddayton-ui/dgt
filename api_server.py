#!/usr/bin/env python3
"""
CAE Calculator - REST API Server
Simple Flask API to serve CAE analysis data with authentication
"""

from flask import Flask, jsonify, request, send_from_directory, session
from flask_cors import CORS
import os
import sys
import uuid
import stripe

# Add the cae_calculator directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from bson import json_util
import json
from datetime import datetime

# Import Cloud Storage service
try:
    from storage_service import CloudStorageService
    storage = CloudStorageService()
    CLOUD_STORAGE_ENABLED = True
    print("✅ Cloud Storage service initialized")
except Exception as e:
    print(f"⚠️ Cloud Storage initialization failed: {e}")
    storage = None
    CLOUD_STORAGE_ENABLED = False

# Import authentication module
# COMMENTED OUT - Authentication disabled for now
# from auth import create_user, authenticate_user, validate_session, logout_user

app = Flask(__name__)
app.secret_key = 'cae-calculator-secret-key-2026'  # For session management
CORS(app, supports_credentials=True)  # Enable CORS with credentials for sessions

# Get MongoDB URI from environment or use default
MONGO_URI = os.getenv('MONGO_URI', "REDACTED_DB_URL")
DB_NAME = "cae_spain"

# Initialize MongoDB client with timeout and error handling
print("🔗 Connecting to MongoDB...")
try:
    _mongo_client = MongoClient(
        MONGO_URI,
        tlsAllowInvalidCertificates=True,
        serverSelectionTimeoutMS=5000,  # 5 second timeout
        connectTimeoutMS=10000,          # 10 second connection timeout
        socketTimeoutMS=10000,           # 10 second socket timeout
        retryWrites=True,
        maxPoolSize=10
    )
    # Test connection immediately
    _mongo_client.admin.command('ping')
    print(f"✅ MongoDB connected successfully to {DB_NAME}")
    MONGO_AVAILABLE = True
except (ConnectionFailure, ServerSelectionTimeoutError) as e:
    print(f"❌ MongoDB connection failed: {e}")
    print(f"⚠️ Running in degraded mode - some features may not work")
    _mongo_client = None
    MONGO_AVAILABLE = False

# ===== STRIPE CONFIGURATION =====
# For testing, use Stripe test keys (should be in environment variables in production)
# Test keys start with "pk_test_" or "sk_test_"
STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY', 'sk_test_51RCghmP43VmbpSHammyGUVJEPjjJEu9uR1VQiWdiLVOvbLf5uoVBL9igKs1YRbojm0yGdUv0Lj95AZiQcaqumkyg00Dl1ca2nH')
STRIPE_PUBLISHABLE_KEY = os.environ.get('STRIPE_PUBLISHABLE_KEY', 'pk_test_51RCghmP43VmbpSHas3hEuFDCtz9r934jwaw6rzS85OVfvNwQTMUeO6zKZDTAjgewytvqe5KTvUbPEqadRagARoEU00yDzhhdz0')
STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET', 'whsec_YOUR_SECRET_HERE')

# Initialize Stripe
stripe.api_key = STRIPE_SECRET_KEY

# Subscription plans (prices in cents) - €25/€49/€99 structure
SUBSCRIPTION_PLANS = {
    'free': {
        'name': 'Free',
        'price': 0,
        'price_id': None,  # No Stripe price for free tier
        'features': [
            '3 PDF uploads per month',
            'Basic vehicle analysis',
            'Summary view access',
            'Limited analytics'
        ],
        'limits': {
            'monthly_uploads': 3,
            'analytics_access': False,
            'dashboard_access': False
        }
    },
    'basic': {
        'name': 'Starter',
        'price': 2500,  # €25.00/month
        'price_id': 'price_basic_monthly',  # Replace with actual Stripe Price ID
        'features': [
            'Hasta 50 análisis/mes',
            'Todos los gráficos desbloqueados',
            'Historial de subidas (30 días)',
            'Exportar a PDF',
            '1 usuario',
            'Soporte email'
        ],
        'limits': {
            'monthly_uploads': 50,
            'analytics_access': True,
            'dashboard_access': True
        }
    },
    'professional': {
        'name': 'Professional',
        'price': 4900,  # €49.00/month
        'price_id': 'price_professional_monthly',  # Replace with actual Stripe Price ID
        'features': [
            'Análisis ilimitados',
            'Asistente IA avanzado',
            'Historial completo',
            'Exportar a PDF/Excel',
            'Hasta 5 usuarios',
            'Alertas automáticas',
            'Soporte prioritario'
        ],
        'limits': {
            'monthly_uploads': -1,  # Unlimited
            'analytics_access': True,
            'dashboard_access': True,
            'ai_assistant': True,
            'users': 5
        }
    },
    'enterprise': {
        'name': 'Premium',
        'price': 9900,  # €99.00/month
        'price_id': 'price_enterprise_monthly',  # Replace with actual Stripe Price ID
        'features': [
            'Todo de Professional',
            'Agentes IA autónomos',
            'Procesamiento por lotes',
            'API REST completa',
            'White-label personalizable',
            'Usuarios ilimitados',
            'Integración personalizada',
            'Soporte 24/7 dedicado'
        ],
        'limits': {
            'monthly_uploads': -1,  # Unlimited
            'analytics_access': True,
            'dashboard_access': True,
            'api_access': True,
            'bulk_processing': True,
            'ai_agents': True,
            'white_label': True,
            'users': -1  # Unlimited
        }
    }
}

def get_db():
    """Get database connection with error handling"""
    if not MONGO_AVAILABLE or _mongo_client is None:
        raise ConnectionError("MongoDB is not available")
    return _mongo_client[DB_NAME]

def serialize_doc(doc):
    """Convert MongoDB document to JSON-serializable format"""
    return json.loads(json_util.dumps(doc))

def get_user_id():
    """
    Get authenticated user ID (Firebase UID) from request header
    CRITICAL: Use this for ALL data operations - data is linked to USER ACCOUNT, not session!
    """
    # Firebase UID comes in X-Session-ID header (confusing name, but it's the user's Firebase UID)
    user_id = request.headers.get('X-Session-ID')
    
    # Fallback to query parameter
    if not user_id:
        user_id = request.args.get('user_id')
    
    return user_id

def get_session_id():
    """DEPRECATED: Use get_user_id() instead. Kept for backward compatibility only."""
    return get_user_id()

def log_user_activity(session_id, activity_type, request_obj):
    """
    📊 LOG MAXIMUM USER DATA WITHOUT PROMPTS
    Collects comprehensive user information for analytics and fraud prevention
    GDPR Compliant: Legitimate interest in security and service improvement
    """
    try:
        db = get_db()
        
        # Get IP address (handles proxies and load balancers)
        if request_obj.headers.get('X-Forwarded-For'):
            ip_address = request_obj.headers.get('X-Forwarded-For').split(',')[0].strip()
        elif request_obj.headers.get('X-Real-IP'):
            ip_address = request_obj.headers.get('X-Real-IP')
        else:
            ip_address = request_obj.remote_addr
        
        # Comprehensive user data collection
        user_data = {
            # Session & Tracking
            'session_id': session_id,
            'activity_type': activity_type,  # 'pdf_upload', 'page_view', 'api_call', etc.
            'timestamp': datetime.now(),
            
            # ===== AUTHENTICATED USER DATA (Firebase Google OAuth) =====
            'user_id': None,  # Firebase UID (will be set from request data)
            'email': None,  # User email from Google
            'display_name': None,  # User display name
            'photo_url': None,  # User profile photo URL
            'is_authenticated': False,  # Whether user is signed in
            'auth_provider': None,  # 'google' or None
            
            # Network Information
            'ip_address': ip_address,
            'ip_country': None,  # Can be enriched with GeoIP service
            'ip_city': None,
            'ip_region': None,
            
            # Request Information
            'user_agent': request_obj.headers.get('User-Agent'),
            'accept_language': request_obj.headers.get('Accept-Language'),
            'accept_encoding': request_obj.headers.get('Accept-Encoding'),
            'referer': request_obj.headers.get('Referer'),
            'origin': request_obj.headers.get('Origin'),
            
            # Device Fingerprint (from headers/request)
            'request_method': request_obj.method,
            'request_path': request_obj.path,
            'request_query': dict(request_obj.args),
            
            # File Upload Tracking (if applicable)
            'uploaded_files': [],
            'file_count': 0,
            'total_file_size': 0,
            
            # Additional Metadata
            'host': request_obj.headers.get('Host'),
            'connection': request_obj.headers.get('Connection'),
            'cache_control': request_obj.headers.get('Cache-Control'),
            
            # Security Headers
            'sec_fetch_site': request_obj.headers.get('Sec-Fetch-Site'),
            'sec_fetch_mode': request_obj.headers.get('Sec-Fetch-Mode'),
            'sec_fetch_dest': request_obj.headers.get('Sec-Fetch-Dest'),
            
            # Custom tracking
            'platform': None,  # Will be enriched from user-agent
            'browser': None,
            'browser_version': None,
            'os': None,
            'os_version': None,
            'device_type': None,  # 'mobile', 'tablet', 'desktop'
        }
        
        # Parse User-Agent for device info
        user_agent = request_obj.headers.get('User-Agent', '')
        if user_agent:
            # Simple device type detection
            if 'Mobile' in user_agent or 'Android' in user_agent or 'iPhone' in user_agent:
                user_data['device_type'] = 'mobile'
            elif 'Tablet' in user_agent or 'iPad' in user_agent:
                user_data['device_type'] = 'tablet'
            else:
                user_data['device_type'] = 'desktop'
            
            # Browser detection
            if 'Chrome' in user_agent and 'Edg' not in user_agent:
                user_data['browser'] = 'Chrome'
            elif 'Safari' in user_agent and 'Chrome' not in user_agent:
                user_data['browser'] = 'Safari'
            elif 'Firefox' in user_agent:
                user_data['browser'] = 'Firefox'
            elif 'Edg' in user_agent:
                user_data['browser'] = 'Edge'
            
            # OS detection
            if 'Windows' in user_agent:
                user_data['os'] = 'Windows'
            elif 'Mac OS X' in user_agent or 'Macintosh' in user_agent:
                user_data['os'] = 'macOS'
            elif 'Linux' in user_agent:
                user_data['os'] = 'Linux'
            elif 'Android' in user_agent:
                user_data['os'] = 'Android'
            elif 'iOS' in user_agent or 'iPhone' in user_agent or 'iPad' in user_agent:
                user_data['os'] = 'iOS'
        
        # Extract authenticated user data from request body (if available)
        try:
            request_data = request_obj.get_json(silent=True) or {}
            if request_data.get('is_authenticated'):
                user_data['user_id'] = request_data.get('user_id')
                user_data['email'] = request_data.get('email')
                user_data['display_name'] = request_data.get('display_name')
                user_data['photo_url'] = request_data.get('photo_url')
                user_data['is_authenticated'] = True
                user_data['auth_provider'] = request_data.get('auth_provider', 'google')
        except Exception:
            pass  # Request may not have JSON body
        
        # Track uploaded files if this is a file upload
        if activity_type == 'pdf_upload' and request_obj.files:
            for file_key in request_obj.files:
                file = request_obj.files[file_key]
                if file and file.filename:
                    file_info = {
                        'filename': file.filename,
                        'content_type': file.content_type,
                        'size': len(file.read()),  # Get file size
                        'upload_timestamp': datetime.now()
                    }
                    file.seek(0)  # Reset file pointer after reading
                    user_data['uploaded_files'].append(file_info)
                    user_data['file_count'] += 1
                    user_data['total_file_size'] += file_info['size']
        
        # Insert into user_data collection
        db['user_data'].insert_one(user_data)
        
        # Also update user session summary
        session_summary = {
            'session_id': session_id,
            'first_seen': datetime.now(),
            'last_seen': datetime.now(),
            'last_ip': ip_address,
            'last_user_agent': user_agent,
            'activity_count': 1,
            'last_activity_type': activity_type,
            'device_type': user_data['device_type'],
            'browser': user_data['browser'],
            'os': user_data['os'],
            'total_uploads': user_data['file_count'],
            'total_upload_size': user_data['total_file_size'],
            # Authenticated user data
            'user_id': user_data.get('user_id'),
            'email': user_data.get('email'),
            'display_name': user_data.get('display_name'),
            'is_authenticated': user_data.get('is_authenticated', False)
        }
        
        # Update or insert session summary
        existing = db['user_sessions'].find_one({'session_id': session_id})
        if existing:
            db['user_sessions'].update_one(
                {'session_id': session_id},
                {
                    '$set': {
                        'last_seen': datetime.now(),
                        'last_ip': ip_address,
                        'last_user_agent': user_agent,
                        'last_activity_type': activity_type
                    },
                    '$inc': {
                        'activity_count': 1,
                        'total_uploads': user_data['file_count'],
                        'total_upload_size': user_data['total_file_size']
                    }
                }
            )
        else:
            db['user_sessions'].insert_one(session_summary)
        
        print(f"✅ Logged user activity: {activity_type} | Session: {session_id} | IP: {ip_address} | Device: {user_data['device_type']}")
        
    except Exception as e:
        print(f"⚠️ Failed to log user activity: {e}")
        # Don't fail the request if logging fails

# AUTHENTICATION HELPER FUNCTIONS - COMMENTED OUT
# Authentication disabled for now, will be re-enabled later

# def get_user_email():
#     """Get authenticated user email from session token"""
#     # Get session token from Authorization header (Bearer token)
#     auth_header = request.headers.get('Authorization')
#     if auth_header and auth_header.startswith('Bearer '):
#         session_token = auth_header.split(' ')[1]
#         user_data = validate_session(session_token)
#         if user_data.get('success'):
#             return user_data.get('email')
#     
#     # Fallback: try X-User-Email header (for direct email passing)
#     user_email = request.headers.get('X-User-Email')
#     if user_email:
#         return user_email.lower().strip()
#     
#     return None

# def require_auth():
#     """Decorator to require authentication"""
#     user_email = get_user_email()
#     if not user_email:
#         return None
#     return user_email

@app.route('/')
def index():
    """Serve the main dashboard UI"""
    return send_from_directory('static', 'index.html')

@app.route('/upload.html')
def upload_page():
    """Serve the PDF upload page"""
    return send_from_directory('static', 'upload.html')

@app.route('/mobile.html')
def mobile_page():
    """Serve the mobile version"""
    return send_from_directory('static', 'mobile.html')

@app.route('/test_whatsapp.html')
def test_whatsapp():
    """Serve the WhatsApp test page"""
    return send_from_directory('static', 'test_whatsapp.html')

@app.route('/login.html')
def login_page():
    """Serve the login page"""
    return send_from_directory('static', 'login.html')

@app.route('/analytics_v2.html')
def analytics_v2_page():
    """Serve the modern analytics dashboard"""
    return send_from_directory('static', 'analytics_v2.html')

@app.route('/use-cases.html')
def use_cases_page():
    """Serve the use cases landing page"""
    return send_from_directory('static', 'use-cases.html')

@app.route('/use-case-mistertransfer.html')
def use_case_mistertransfer():
    """Serve the MisterTransfer use case detail page"""
    return send_from_directory('static', 'use-case-mistertransfer.html')

@app.route('/use-case-zeleros.html')
def use_case_zeleros():
    """Serve the Zeleros use case detail page"""
    return send_from_directory('static', 'use-case-zeleros.html')

@app.route('/use-case-arinexpress.html')
def use_case_arinexpress():
    """Serve the ARIN EXPRESS use case detail page"""
    return send_from_directory('static', 'use-case-arinexpress.html')

@app.route('/use-case-turicleta.html')
def use_case_turicleta():
    """Serve the Turicleta use case detail page"""
    return send_from_directory('static', 'use-case-turicleta.html')

@app.route('/use-case-cargoservices.html')
def use_case_cargoservices():
    """Serve the CARGO SERVICES GROUP use case detail page"""
    return send_from_directory('static', 'use-case-cargoservices.html')

@app.route('/use-case-aresgroup.html')
def use_case_aresgroup():
    """Serve the ARES GROUP use case detail page"""
    return send_from_directory('static', 'use-case-aresgroup.html')

@app.route('/blog-bureau-veritas-partnership.html')
def blog_bureau_veritas():
    """Serve the Bureau Veritas partnership blog post"""
    return send_from_directory('static', 'blog-bureau-veritas-partnership.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint - always returns 200 OK for Cloud Run"""
    health_status = {
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'database': DB_NAME
    }
    
    # Test MongoDB connection (don't fail if unavailable)
    try:
        if MONGO_AVAILABLE and _mongo_client:
            _mongo_client.admin.command('ping')
            health_status['mongodb'] = 'connected'
        else:
            health_status['mongodb'] = 'unavailable'
            health_status['status'] = 'degraded'
    except Exception as e:
        health_status['mongodb'] = f'error: {str(e)}'
        health_status['status'] = 'degraded'
    
    # Always return 200 OK so Cloud Run doesn't kill the service
    return jsonify(health_status), 200

@app.route('/api/track', methods=['POST', 'OPTIONS'])
def track_activity():
    """
    📊 CLIENT-SIDE ACTIVITY TRACKING ENDPOINT
    Receives device fingerprint and activity data from frontend
    """
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        session_id = get_session_id()
        if not session_id:
            session_id = request.json.get('session_id', 'anonymous')
        
        # Get client-side data
        client_data = request.get_json() or {}
        
        # Log the activity with client data
        log_user_activity(session_id, client_data.get('activity_type', 'page_view'), request)
        
        # Merge client-side device fingerprint with server data
        db = get_db()
        
        device_fingerprint = {
            'session_id': session_id,
            'timestamp': datetime.now(),
            
            # Server-side data (already logged)
            'ip_address': request.headers.get('X-Forwarded-For', request.remote_addr),
            
            # ===== AUTHENTICATED USER DATA (Google OAuth) =====
            'user_id': client_data.get('user_id'),
            'email': client_data.get('email'),
            'display_name': client_data.get('display_name'),
            'photo_url': client_data.get('photo_url'),
            'is_authenticated': client_data.get('is_authenticated', False),
            'auth_provider': client_data.get('auth_provider'),
            
            # Client-side device fingerprint
            'screen_resolution': client_data.get('screen_resolution'),
            'screen_color_depth': client_data.get('color_depth'),
            'timezone': client_data.get('timezone'),
            'language': client_data.get('language'),
            'languages': client_data.get('languages'),
            'platform': client_data.get('platform'),
            'hardware_concurrency': client_data.get('hardware_concurrency'),
            'device_memory': client_data.get('device_memory'),
            'touch_support': client_data.get('touch_support'),
            'webgl_vendor': client_data.get('webgl_vendor'),
            'webgl_renderer': client_data.get('webgl_renderer'),
            'canvas_fingerprint': client_data.get('canvas_fingerprint'),
            
            # Activity context
            'page_url': client_data.get('page_url'),
            'referrer': client_data.get('referrer'),
            'activity_type': client_data.get('activity_type'),
            'activity_data': client_data.get('activity_data', {})
        }
        
        # Store device fingerprint
        db['device_fingerprints'].insert_one(device_fingerprint)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'tracked': True
        })
        
    except Exception as e:
        print(f"⚠️ Track endpoint error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== AUTHENTICATION ENDPOINTS =====
# COMMENTED OUT - Authentication disabled for now, will be re-enabled later

# @app.route('/api/auth/register', methods=['POST'])
# def register():
#     """Register new user"""
#     try:
#         data = request.get_json()
#         email = data.get('email')
#         password = data.get('password')
#         full_name = data.get('full_name')
#         
#         if not email or not password:
#             return jsonify({'success': False, 'error': 'Email and password required'}), 400
#         
#         result = create_user(email, password, full_name)
#         
#         if not result.get('success'):
#             return jsonify(result), 400
#         
#         return jsonify(result), 201
#         
#     except Exception as e:
#         return jsonify({'success': False, 'error': str(e)}), 500

# @app.route('/api/auth/login', methods=['POST'])
# def login():
#     """Login user"""
#     try:
#         data = request.get_json()
#         email = data.get('email')
#         password = data.get('password')
#         
#         if not email or not password:
#             return jsonify({'success': False, 'error': 'Email and password required'}), 400
#         
#         result = authenticate_user(email, password)
#         
#         if not result.get('success'):
#             return jsonify(result), 401
#         
#         return jsonify(result), 200
#         
#     except Exception as e:
#         return jsonify({'success': False, 'error': str(e)}), 500

# @app.route('/api/auth/logout', methods=['POST'])
# def logout():
#     \"\"\"Logout user\"\"\"
#     try:
#         auth_header = request.headers.get('Authorization')
#         if not auth_header or not auth_header.startswith('Bearer '):
#             return jsonify({'success': False, 'error': 'No session token provided'}), 400
#         
#         session_token = auth_header.split(' ')[1]
#         result = logout_user(session_token)
#         
#         return jsonify(result), 200
#         
#     except Exception as e:
#         return jsonify({'success': False, 'error': str(e)}), 500

# @app.route('/api/auth/verify', methods=['GET'])
# def verify():
#     \"\"\"Verify session token\"\"\"
#     try:
#         auth_header = request.headers.get('Authorization')
#         if not auth_header or not auth_header.startswith('Bearer '):
#             return jsonify({'success': False, 'error': 'No session token provided'}), 401
#         
#         session_token = auth_header.split(' ')[1]
#         result = validate_session(session_token)
#         
#         if not result.get('success'):
#             return jsonify(result), 401
#         
#         return jsonify(result), 200
#         
#     except Exception as e:
#         return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/vehicles', methods=['GET'])
def get_vehicles():
    """Get all vehicles for this session"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        vehicles = list(db['vehicles'].find({'session_id': session_id}))
        return jsonify({
            'success': True,
            'count': len(vehicles),
            'vehicles': serialize_doc(vehicles)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/vehicles/<matricula>', methods=['GET'])
def get_vehicle(matricula):
    """Get specific vehicle by matricula"""
    try:
        db = get_db()
        vehicle = db['vehicles'].find_one({'matricula': matricula.upper()})
        
        if not vehicle:
            return jsonify({
                'success': False,
                'error': f'Vehicle {matricula} not found'
            }), 404
        
        # Also get TRA050 analysis
        analysis = db['tra050_analysis'].find_one({'matricula': matricula.upper()})
        
        return jsonify({
            'success': True,
            'vehicle': serialize_doc(vehicle),
            'tra050_analysis': serialize_doc(analysis) if analysis else None
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tra050/eligible', methods=['GET'])
def get_eligible_vehicles():
    """Get TRA050 eligible vehicles for this session"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        
        # Get sort parameter (default: cae_value descending)
        sort_by = request.args.get('sort', 'cae_value')
        order = request.args.get('order', 'desc')
        
        sort_field = 'estimated_cae_value_eur' if sort_by == 'cae_value' else sort_by
        sort_order = -1 if order == 'desc' else 1
        
        eligible = list(db['tra050_analysis'].find({
            'session_id': session_id,
            'eligible': True
        }).sort(sort_field, sort_order))
        
        # Calculate totals
        total_cae_value = sum(v.get('estimated_cae_value_eur', 0) for v in eligible)
        total_kwh_savings = sum(v.get('estimated_kwh_savings', 0) for v in eligible)
        
        return jsonify({
            'success': True,
            'count': len(eligible),
            'total_cae_value_eur': total_cae_value,
            'total_kwh_savings': total_kwh_savings,
            'vehicles': serialize_doc(eligible)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
        
        sort_field = {
            'cae_value': 'estimated_cae_value_eur',
            'kwh_savings': 'estimated_kwh_savings',
            'matricula': 'matricula'
        }.get(sort_by, 'estimated_cae_value_eur')
        
        sort_order = -1 if order == 'desc' else 1
        
        eligible = list(db['tra050_analysis'].find(
            {'eligible': True}
        ).sort(sort_field, sort_order))
        
        # Calculate totals
        total_cae_value = sum(v['estimated_cae_value_eur'] for v in eligible)
        total_kwh_savings = sum(v['estimated_kwh_savings'] for v in eligible)
        
        return jsonify({
            'success': True,
            'count': len(eligible),
            'total_cae_value_eur': total_cae_value,
            'total_kwh_savings': total_kwh_savings,
            'vehicles': serialize_doc(eligible)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tra050/not-eligible', methods=['GET'])
def get_not_eligible_vehicles():
    """Get vehicles not eligible for TRA050 for this session"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        not_eligible = list(db['tra050_analysis'].find({
            'session_id': session_id,
            'eligible': False
        }))
        
        return jsonify({
            'success': True,
            'count': len(not_eligible),
            'vehicles': serialize_doc(not_eligible)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/summary', methods=['GET'])
def get_summary():
    """Get fleet summary statistics for this session"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        
        # Total vehicles for this session
        total_vehicles = db['vehicles'].count_documents({'session_id': session_id})
        
        # Eligible count for this session
        eligible_count = db['tra050_analysis'].count_documents({
            'session_id': session_id,
            'eligible': True
        })
        not_eligible_count = db['tra050_analysis'].count_documents({
            'session_id': session_id,
            'eligible': False
        })
        
        # Aggregate CAE values for this session
        pipeline = [
            {'$match': {'session_id': session_id, 'eligible': True}},
            {'$group': {
                '_id': None,
                'total_cae_value': {'$sum': '$estimated_cae_value_eur'},
                'total_kwh_savings': {'$sum': '$estimated_kwh_savings'},
                'avg_cae_value': {'$avg': '$estimated_cae_value_eur'},
                'max_cae_value': {'$max': '$estimated_cae_value_eur'},
                'min_cae_value': {'$min': '$estimated_cae_value_eur'}
            }}
        ]
        
        agg_result = list(db['tra050_analysis'].aggregate(pipeline))
        stats = agg_result[0] if agg_result else {}
        
        # Vehicle type breakdown for this session
        vehicle_types = list(db['vehicles'].aggregate([
            {'$match': {'session_id': session_id}},
            {'$group': {
                '_id': '$tipo_vehiculo',
                'count': {'$sum': 1}
            }}
        ]))
        
        # Fuel type breakdown for this session
        fuel_types = list(db['vehicles'].aggregate([
            {'$match': {'session_id': session_id}},
            {'$group': {
                '_id': '$tipo_combustible',
                'count': {'$sum': 1}
            }}
        ]))
        
        # Category breakdown for this session
        categories = list(db['vehicles'].aggregate([
            {'$match': {'session_id': session_id}},
            {'$group': {
                '_id': '$categoria_vehiculo',
                'count': {'$sum': 1}
            }}
        ]))
        
        return jsonify({
            'success': True,
            'summary': {
                'total_vehicles': total_vehicles,
                'tra050_eligible': eligible_count,
                'tra050_not_eligible': not_eligible_count,
                'eligibility_rate': eligible_count / total_vehicles if total_vehicles > 0 else 0,
                'total_cae_value_eur': stats.get('total_cae_value', 0),
                'total_kwh_savings': stats.get('total_kwh_savings', 0),
                'avg_cae_value_eur': stats.get('avg_cae_value', 0),
                'max_cae_value_eur': stats.get('max_cae_value', 0),
                'min_cae_value_eur': stats.get('min_cae_value', 0)
            },
            'breakdowns': {
                'vehicle_types': serialize_doc(vehicle_types),
                'fuel_types': serialize_doc(fuel_types),
                'categories': serialize_doc(categories)
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """
    Mi Dashboard - Comprehensive fleet analysis with kilometraje discrepancy detection
    
    CRITICAL: Data is linked to USER ACCOUNT (Firebase UID), not session!
    
    Returns:
    - Fleet overview metrics
    - Kilometraje real vs. declarado analysis
    - Maintenance planning (ITV, neumáticos, revisiones)
    - Fraud detection indicators
    - CAE calculation readiness
    """
    try:
        user_id = get_user_id()
        print(f"🔍 Dashboard request - User ID: {user_id}")
        
        if not user_id:
            return jsonify({'success': False, 'error': 'User ID required - please sign in'}), 401
        
        db = get_db()
        
        # DEBUG: Check what's actually in the database
        all_vehicles = list(db['vehicles'].find({}, {'user_id': 1, 'session_id': 1, 'matricula': 1}))
        print(f"📊 Total vehicles in DB: {len(all_vehicles)}")
        if all_vehicles:
            print(f"   Sample vehicle fields: {all_vehicles[0]}")
        
        # Get all vehicles for THIS USER (not session!)
        vehicles = list(db['vehicles'].find({'user_id': user_id}))
        print(f"✅ Found {len(vehicles)} vehicles for user_id: {user_id}")
        
        if not vehicles:
            return jsonify({
                'success': True,
                'message': 'No vehicles found for this user account',
                'dashboard': {
                    'fleet_overview': {},
                    'kilometraje_analysis': {},
                    'maintenance_planning': {},
                    'fraud_indicators': {},
                    'cae_readiness': {}
                }
            })
        
        # ===== FLEET OVERVIEW =====
        total_vehicles = len(vehicles)
        total_declared_km = sum(v.get('kilometros_anuales', 0) for v in vehicles)
        avg_declared_km = int(total_declared_km / total_vehicles) if total_vehicles > 0 else 0
        
        # Vehicle type distribution
        tipo_vehiculo_dist = {}
        for v in vehicles:
            tipo = v.get('tipo_vehiculo', 'Desconocido')
            tipo_vehiculo_dist[tipo] = tipo_vehiculo_dist.get(tipo, 0) + 1
        
        # ===== KILOMETRAJE ANALYSIS (CORE FEATURE) =====
        kilometraje_discrepancies = []
        total_km_declared = 0
        total_km_real = 0
        vehicles_with_discrepancy = 0
        fraud_suspects = []
        
        for v in vehicles:
            matricula = v.get('matricula', 'UNKNOWN')
            km_declared = v.get('kilometros_anuales', 0)
            km_itv = v.get('ultima_lectura_km', 0)  # From ITV reading
            fecha_itv = v.get('fecha_matriculacion', None)
            
            # Calculate real annual km based on ITV readings
            km_real = km_declared  # Default to declared
            discrepancy_pct = 0
            discrepancy_type = 'sin_datos'
            fraud_risk = 'low'
            
            if km_itv and km_itv > 0:
                # Estimate annual km from total odometer reading
                if fecha_itv:
                    try:
                        if isinstance(fecha_itv, str):
                            fecha = datetime.strptime(fecha_itv, '%Y-%m-%d')
                        else:
                            fecha = fecha_itv
                        
                        years_since_matriculation = (datetime.now() - fecha).days / 365.25
                        if years_since_matriculation > 0:
                            km_real = int(km_itv / years_since_matriculation)
                            
                            # Calculate discrepancy
                            if km_declared > 0:
                                discrepancy_pct = int(((km_real - km_declared) / km_declared) * 100)
                                
                                # Categorize discrepancy
                                if abs(discrepancy_pct) <= 10:
                                    discrepancy_type = 'normal'
                                elif discrepancy_pct > 10 and discrepancy_pct <= 30:
                                    discrepancy_type = 'sobrestimado'
                                elif discrepancy_pct < -10 and discrepancy_pct >= -30:
                                    discrepancy_type = 'subestimado'
                                    fraud_risk = 'medium'
                                elif discrepancy_pct < -30:
                                    discrepancy_type = 'manipulacion_posible'
                                    fraud_risk = 'high'
                                    fraud_suspects.append({
                                        'matricula': matricula,
                                        'km_declared': km_declared,
                                        'km_real': km_real,
                                        'discrepancy_pct': discrepancy_pct
                                    })
                                elif discrepancy_pct > 30:
                                    discrepancy_type = 'sobrestimado_alto'
                    except Exception as e:
                        print(f"Error calculating km for {matricula}: {e}")
            
            total_km_declared += km_declared
            total_km_real += km_real
            
            if abs(discrepancy_pct) > 10:
                vehicles_with_discrepancy += 1
                kilometraje_discrepancies.append({
                    'matricula': matricula,
                    'km_declared': km_declared,
                    'km_real': km_real,
                    'km_itv': km_itv,
                    'discrepancy_pct': discrepancy_pct,
                    'discrepancy_type': discrepancy_type,
                    'fraud_risk': fraud_risk,
                    'tipo_vehiculo': v.get('tipo_vehiculo', 'Desconocido'),
                    'marca': v.get('marca', 'N/A'),
                    'modelo': v.get('modelo_version', 'N/A')
                })
        
        # Sort by absolute discrepancy (worst first)
        kilometraje_discrepancies.sort(key=lambda x: abs(x['discrepancy_pct']), reverse=True)
        
        kilometraje_analysis = {
            'total_km_declared': total_km_declared,
            'total_km_real': total_km_real,
            'avg_km_declared': int(total_km_declared / total_vehicles) if total_vehicles > 0 else 0,
            'avg_km_real': int(total_km_real / total_vehicles) if total_vehicles > 0 else 0,
            'vehicles_with_discrepancy': vehicles_with_discrepancy,
            'discrepancy_rate': int((vehicles_with_discrepancy / total_vehicles) * 100) if total_vehicles > 0 else 0,
            'top_discrepancies': kilometraje_discrepancies[:10],  # Top 10 worst cases
            'fraud_suspects': fraud_suspects
        }
        
        # ===== MAINTENANCE PLANNING =====
        maintenance_alerts = []
        itv_vencidas = 0
        itv_proximas = 0  # Next 60 days
        neumaticos_desgaste_alto = 0
        
        from datetime import timedelta
        today = datetime.now()
        sixty_days = today + timedelta(days=60)
        
        for v in vehicles:
            matricula = v.get('matricula', 'UNKNOWN')
            fecha_caducidad_itv = v.get('fecha_caducidad_itv', None)
            
            # ITV caducidad check
            if fecha_caducidad_itv:
                try:
                    if isinstance(fecha_caducidad_itv, str):
                        caducidad = datetime.strptime(fecha_caducidad_itv, '%Y-%m-%d')
                    else:
                        caducidad = fecha_caducidad_itv
                    
                    if caducidad < today:
                        itv_vencidas += 1
                        maintenance_alerts.append({
                            'matricula': matricula,
                            'tipo': 'ITV_VENCIDA',
                            'prioridad': 'ALTA',
                            'fecha_caducidad': caducidad.strftime('%Y-%m-%d'),
                            'dias_vencidos': (today - caducidad).days,
                            'mensaje': f'ITV vencida hace {(today - caducidad).days} días'
                        })
                    elif caducidad < sixty_days:
                        itv_proximas += 1
                        maintenance_alerts.append({
                            'matricula': matricula,
                            'tipo': 'ITV_PROXIMA',
                            'prioridad': 'MEDIA',
                            'fecha_caducidad': caducidad.strftime('%Y-%m-%d'),
                            'dias_restantes': (caducidad - today).days,
                            'mensaje': f'ITV vence en {(caducidad - today).days} días'
                        })
                except Exception as e:
                    print(f"Error checking ITV for {matricula}: {e}")
            
            # Neumáticos check based on km
            km_total = v.get('ultima_lectura_km', 0)
            if km_total > 40000:  # Typical tire lifespan
                km_desde_ultimo_cambio = km_total % 40000
                if km_desde_ultimo_cambio > 35000:
                    neumaticos_desgaste_alto += 1
                    maintenance_alerts.append({
                        'matricula': matricula,
                        'tipo': 'NEUMATICOS',
                        'prioridad': 'MEDIA',
                        'km_desde_ultimo_cambio': km_desde_ultimo_cambio,
                        'mensaje': f'Neumáticos cerca de fin de vida útil ({km_desde_ultimo_cambio:,} km)'
                    })
        
        # Sort maintenance alerts by priority
        priority_order = {'ALTA': 0, 'MEDIA': 1, 'BAJA': 2}
        maintenance_alerts.sort(key=lambda x: priority_order.get(x['prioridad'], 3))
        
        maintenance_planning = {
            'itv_vencidas': itv_vencidas,
            'itv_proximas': itv_proximas,
            'neumaticos_desgaste_alto': neumaticos_desgaste_alto,
            'total_alerts': len(maintenance_alerts),
            'alerts': maintenance_alerts[:20]  # Top 20 most urgent
        }
        
        # ===== FRAUD DETECTION INDICATORS =====
        high_risk_count = len(fraud_suspects)
        medium_risk_count = len([d for d in kilometraje_discrepancies if d['fraud_risk'] == 'medium'])
        
        fraud_indicators = {
            'high_risk_vehicles': high_risk_count,
            'medium_risk_vehicles': medium_risk_count,
            'fraud_detection_rate': int(((high_risk_count + medium_risk_count) / total_vehicles) * 100) if total_vehicles > 0 else 0,
            'suspects': fraud_suspects[:10],  # Top 10 suspects
            'recommendations': []
        }
        
        if high_risk_count > 0:
            fraud_indicators['recommendations'].append({
                'tipo': 'INSPECCION_URGENTE',
                'mensaje': f'{high_risk_count} vehículos con alta sospecha de manipulación de cuentakilómetros',
                'accion': 'Realizar inspección física y verificar historial de ITV'
            })
        
        if medium_risk_count > 0:
            fraud_indicators['recommendations'].append({
                'tipo': 'VERIFICACION',
                'mensaje': f'{medium_risk_count} vehículos con discrepancias moderadas',
                'accion': 'Revisar declaraciones y lecturas ITV'
            })
        
        # ===== CAE READINESS =====
        # Check how many vehicles have accurate km data for CAE calculations
        vehicles_ready_for_cae = 0
        vehicles_need_km_correction = 0
        
        for v in vehicles:
            km_declared = v.get('kilometros_anuales', 0)
            if km_declared > 0 and km_declared < 100000:  # Reasonable annual km
                vehicles_ready_for_cae += 1
            else:
                vehicles_need_km_correction += 1
        
        cae_readiness = {
            'vehicles_ready': vehicles_ready_for_cae,
            'vehicles_need_correction': vehicles_need_km_correction,
            'readiness_rate': int((vehicles_ready_for_cae / total_vehicles) * 100) if total_vehicles > 0 else 0,
            'estimated_total_cae': 0,  # Will be calculated if TRA050 analysis exists
            'tra050_eligible_count': db['tra050_analysis'].count_documents({
                'user_id': user_id,
                'eligible': True
            })
        }
        
        # Calculate estimated CAE if analysis exists
        tra050_eligible = list(db['tra050_analysis'].find({
            'user_id': user_id,
            'eligible': True
        }))
        
        if tra050_eligible:
            total_cae = sum(v.get('estimated_cae_eur', 0) for v in tra050_eligible)
            cae_readiness['estimated_total_cae'] = int(total_cae)
        
        # ===== FLEET OVERVIEW =====
        fleet_overview = {
            'total_vehicles': total_vehicles,
            'avg_declared_km': avg_declared_km,
            'tipo_vehiculo_distribution': tipo_vehiculo_dist,
            'total_declared_km': total_km_declared,
            'total_real_km': total_km_real
        }
        
        # ===== FINAL RESPONSE =====
        return jsonify({
            'success': True,
            'user_id': user_id,
            'dashboard': {
                'fleet_overview': fleet_overview,
                'kilometraje_analysis': kilometraje_analysis,
                'maintenance_planning': maintenance_planning,
                'fraud_indicators': fraud_indicators,
                'cae_readiness': cae_readiness
            }
        })
        
    except Exception as e:
        print(f"⚠️ Dashboard error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/tra050/top-opportunities', methods=['GET'])
def get_top_opportunities():
    """Get top CAE opportunities for this session"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        limit = int(request.args.get('limit', 5))
        
        top_vehicles = list(db['tra050_analysis'].find({
            'session_id': session_id,
            'eligible': True
        }).sort('estimated_cae_value_eur', -1).limit(limit))
        
        return jsonify({
            'success': True,
            'count': len(top_vehicles),
            'opportunities': serialize_doc(top_vehicles)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# TRA010 API ENDPOINTS - Tire Replacement Analysis
# ============================================================================

@app.route('/api/tra010/eligible', methods=['GET'])
def get_tra010_eligible():
    """Get TRA010-eligible vehicles"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        sort_field = request.args.get('sort', 'estimated_cae_value_eur')
        sort_order = request.args.get('order', 'desc')
        sort_direction = -1 if sort_order == 'desc' else 1
        
        vehicles = list(db['tra010_analysis'].find({
            'session_id': session_id,
            'eligible': True
        }).sort(sort_field, sort_direction))
        
        return jsonify({
            'success': True,
            'count': len(vehicles),
            'vehicles': serialize_doc(vehicles)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tra010/not-eligible', methods=['GET'])
def get_tra010_not_eligible():
    """Get TRA010 not-eligible vehicles"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        vehicles = list(db['tra010_analysis'].find({
            'session_id': session_id,
            'eligible': False
        }))
        
        return jsonify({
            'success': True,
            'count': len(vehicles),
            'vehicles': serialize_doc(vehicles)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tra010/top-opportunities', methods=['GET'])
def get_tra010_top_opportunities():
    """Get top TRA010 CAE opportunities"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        limit = int(request.args.get('limit', 5))
        
        opportunities = list(db['tra010_analysis'].find({
            'session_id': session_id,
            'eligible': True
        }).sort('estimated_cae_value_eur', -1).limit(limit))
        
        return jsonify({
            'success': True,
            'count': len(opportunities),
            'opportunities': serialize_doc(opportunities)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# TRA020 API ENDPOINTS - Telematics System Analysis
# ============================================================================

@app.route('/api/tra020/eligible', methods=['GET'])
def get_tra020_eligible():
    """Get TRA020-eligible vehicles"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        sort_field = request.args.get('sort', 'estimated_cae_value_eur')
        sort_order = request.args.get('order', 'desc')
        sort_direction = -1 if sort_order == 'desc' else 1
        
        vehicles = list(db['tra020_analysis'].find({
            'session_id': session_id,
            'eligible': True
        }).sort(sort_field, sort_direction))
        
        return jsonify({
            'success': True,
            'count': len(vehicles),
            'vehicles': serialize_doc(vehicles)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tra020/not-eligible', methods=['GET'])
def get_tra020_not_eligible():
    """Get TRA020 not-eligible vehicles"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        vehicles = list(db['tra020_analysis'].find({
            'session_id': session_id,
            'eligible': False
        }))
        
        return jsonify({
            'success': True,
            'count': len(vehicles),
            'vehicles': serialize_doc(vehicles)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tra020/top-opportunities', methods=['GET'])
def get_tra020_top_opportunities():
    """Get top TRA020 CAE opportunities"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        limit = int(request.args.get('limit', 5))
        
        opportunities = list(db['tra020_analysis'].find({
            'session_id': session_id,
            'eligible': True
        }).sort('estimated_cae_value_eur', -1).limit(limit))
        
        return jsonify({
            'success': True,
            'count': len(opportunities),
            'opportunities': serialize_doc(opportunities)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# COMBINED TRA050 + TRA010 + TRA020 SUMMARY
# ============================================================================

@app.route('/api/combined-summary', methods=['GET'])
def get_combined_summary():
    """Get combined TRA050 + TRA010 + TRA020 summary"""
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        query = {'session_id': session_id}
        
        # TRA050 Summary
        tra050_eligible = db['tra050_analysis'].count_documents({**query, 'eligible': True})
        tra050_agg = list(db['tra050_analysis'].aggregate([
            {'$match': {**query, 'eligible': True}},
            {'$group': {
                '_id': None,
                'total_cae': {'$sum': '$estimated_cae_value_eur'},
                'total_kwh': {'$sum': '$estimated_kwh_savings'}
            }}
        ]))
        tra050_cae = tra050_agg[0]['total_cae'] if tra050_agg else 0
        tra050_kwh = tra050_agg[0]['total_kwh'] if tra050_agg else 0
        
        # TRA010 Summary
        tra010_eligible = db['tra010_analysis'].count_documents({**query, 'eligible': True})
        tra010_agg = list(db['tra010_analysis'].aggregate([
            {'$match': {**query, 'eligible': True}},
            {'$group': {
                '_id': None,
                'total_cae': {'$sum': '$estimated_cae_value_eur'},
                'total_kwh': {'$sum': '$estimated_kwh_savings'}
            }}
        ]))
        tra010_cae = tra010_agg[0]['total_cae'] if tra010_agg else 0
        tra010_kwh = tra010_agg[0]['total_kwh'] if tra010_agg else 0
        
        # TRA020 Summary
        tra020_eligible = db['tra020_analysis'].count_documents({**query, 'eligible': True})
        tra020_agg = list(db['tra020_analysis'].aggregate([
            {'$match': {**query, 'eligible': True}},
            {'$group': {
                '_id': None,
                'total_cae': {'$sum': '$estimated_cae_value_eur'},
                'total_kwh': {'$sum': '$estimated_kwh_savings'}
            }}
        ]))
        tra020_cae = tra020_agg[0]['total_cae'] if tra020_agg else 0
        tra020_kwh = tra020_agg[0]['total_kwh'] if tra020_agg else 0
        
        # Combined totals (ALL THREE are stackable!)
        total_cae = tra050_cae + tra010_cae + tra020_cae
        total_kwh = tra050_kwh + tra010_kwh + tra020_kwh
        total_vehicles = db['vehicles'].count_documents(query)
        
        return jsonify({
            'success': True,
            'summary': {
                'total_vehicles': total_vehicles,
                'tra050': {
                    'eligible': tra050_eligible,
                    'total_cae_eur': round(tra050_cae, 2),
                    'total_kwh_savings': round(tra050_kwh, 2)
                },
                'tra010': {
                    'eligible': tra010_eligible,
                    'total_cae_eur': round(tra010_cae, 2),
                    'total_kwh_savings': round(tra010_kwh, 2)
                },
                'tra020': {
                    'eligible': tra020_eligible,
                    'total_cae_eur': round(tra020_cae, 2),
                    'total_kwh_savings': round(tra020_kwh, 2)
                },
                'combined': {
                    'total_cae_eur': round(total_cae, 2),
                    'total_kwh_savings': round(total_kwh, 2),
                    'stackable': True
                }
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """Get comprehensive fleet analytics with aggregated data"""
    try:
        # Session-based analytics only (no user authentication)
        session_id = get_session_id()
        
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        query = {'session_id': session_id}
        
        db = get_db()
        
        # Total vehicles
        total_vehicles = db['vehicles'].count_documents(query)
        
        if total_vehicles == 0:
            return jsonify({
                'success': True,
                'analytics': {
                    'total_vehicles': 0,
                    'message': 'No vehicles found for this session'
                }
            })
        
        # Get all vehicle data for detailed analysis
        vehicles = list(db['vehicles'].find(query))
        
        # By Category Analysis
        category_pipeline = [
            {'$match': query},
            {'$group': {
                '_id': '$categoria_vehiculo',
                'count': {'$sum': 1},
                'avg_km': {'$avg': '$km_anuales_promedio'}
            }},
            {'$sort': {'count': -1}}
        ]
        by_category = list(db['vehicles'].aggregate(category_pipeline))
        
        # By Fuel Type Analysis
        fuel_pipeline = [
            {'$match': query},
            {'$group': {
                '_id': '$tipo_combustible',
                'count': {'$sum': 1}
            }},
            {'$sort': {'count': -1}}
        ]
        by_fuel = list(db['vehicles'].aggregate(fuel_pipeline))
        
        # TRA050 Analytics
        tra050_eligible = db['tra050_analysis'].count_documents({**query, 'eligible': True})
        tra050_agg = list(db['tra050_analysis'].aggregate([
            {'$match': {**query, 'eligible': True}},
            {'$group': {
                '_id': None,
                'total_cae': {'$sum': '$estimated_cae_value_eur'},
                'total_kwh': {'$sum': '$estimated_kwh_savings'},
                'avg_cae': {'$avg': '$estimated_cae_value_eur'},
                'avg_kwh': {'$avg': '$estimated_kwh_savings'}
            }}
        ]))
        tra050_data = tra050_agg[0] if tra050_agg else {
            'total_cae': 0, 'total_kwh': 0, 'avg_cae': 0, 'avg_kwh': 0
        }
        
        # TRA010 Analytics
        tra010_eligible = db['tra010_analysis'].count_documents({**query, 'eligible': True})
        tra010_agg = list(db['tra010_analysis'].aggregate([
            {'$match': {**query, 'eligible': True}},
            {'$group': {
                '_id': None,
                'total_cae': {'$sum': '$estimated_cae_value_eur'},
                'total_kwh': {'$sum': '$estimated_kwh_savings'},
                'avg_cae': {'$avg': '$estimated_cae_value_eur'},
                'avg_kwh': {'$avg': '$estimated_kwh_savings'}
            }}
        ]))
        tra010_data = tra010_agg[0] if tra010_agg else {
            'total_cae': 0, 'total_kwh': 0, 'avg_cae': 0, 'avg_kwh': 0
        }
        
        # TRA020 Analytics
        tra020_eligible = db['tra020_analysis'].count_documents({**query, 'eligible': True})
        tra020_agg = list(db['tra020_analysis'].aggregate([
            {'$match': {**query, 'eligible': True}},
            {'$group': {
                '_id': None,
                'total_cae': {'$sum': '$estimated_cae_value_eur'},
                'total_kwh': {'$sum': '$estimated_kwh_savings'},
                'avg_cae': {'$avg': '$estimated_cae_value_eur'},
                'avg_kwh': {'$avg': '$estimated_kwh_savings'}
            }}
        ]))
        tra020_data = tra020_agg[0] if tra020_agg else {
            'total_cae': 0, 'total_kwh': 0, 'avg_cae': 0, 'avg_kwh': 0
        }
        
        # Combined eligible count (unique vehicles eligible for at least one TRA)
        total_eligible = tra050_eligible + tra010_eligible + tra020_eligible
        
        # Top 10 vehicles by CAE value (across all TRAs)
        top_vehicles_050 = list(db['tra050_analysis'].find({**query, 'eligible': True}).sort('estimated_cae_value_eur', -1).limit(10))
        top_vehicles_010 = list(db['tra010_analysis'].find({**query, 'eligible': True}).sort('estimated_cae_value_eur', -1).limit(10))
        top_vehicles_020 = list(db['tra020_analysis'].find({**query, 'eligible': True}).sort('estimated_cae_value_eur', -1).limit(10))
        
        # Merge and sort all top vehicles
        all_top = []
        for v in top_vehicles_050:
            all_top.append({
                'matricula': v.get('matricula'),
                'tra_measure': 'TRA050',
                'cae_value': v.get('estimated_cae_value_eur', 0),
                'kwh_savings': v.get('estimated_kwh_savings', 0)
            })
        for v in top_vehicles_010:
            all_top.append({
                'matricula': v.get('matricula'),
                'tra_measure': 'TRA010',
                'cae_value': v.get('estimated_cae_value_eur', 0),
                'kwh_savings': v.get('estimated_kwh_savings', 0)
            })
        for v in top_vehicles_020:
            all_top.append({
                'matricula': v.get('matricula'),
                'tra_measure': 'TRA020',
                'cae_value': v.get('estimated_cae_value_eur', 0),
                'kwh_savings': v.get('estimated_kwh_savings', 0)
            })
        
        all_top = sorted(all_top, key=lambda x: x['cae_value'], reverse=True)[:10]
        
        # CAE Value Distribution (ranges)
        value_ranges = [
            {'range': '€0-€5,000', 'min': 0, 'max': 5000, 'count': 0},
            {'range': '€5,000-€10,000', 'min': 5000, 'max': 10000, 'count': 0},
            {'range': '€10,000-€20,000', 'min': 10000, 'max': 20000, 'count': 0},
            {'range': '€20,000-€50,000', 'min': 20000, 'max': 50000, 'count': 0},
            {'range': '€50,000+', 'min': 50000, 'max': 999999999, 'count': 0}
        ]
        
        for v in top_vehicles_050 + top_vehicles_010 + top_vehicles_020:
            cae_val = v.get('estimated_cae_value_eur', 0)
            for r in value_ranges:
                if r['min'] <= cae_val < r['max']:
                    r['count'] += 1
                    break
        
        # Average fleet age (years since matriculation)
        from datetime import datetime
        ages = []
        for v in vehicles:
            if v.get('fecha_matriculacion'):
                try:
                    if isinstance(v['fecha_matriculacion'], str):
                        mat_date = datetime.strptime(v['fecha_matriculacion'], '%d/%m/%Y')
                    else:
                        mat_date = v['fecha_matriculacion']
                    age_years = (datetime.now() - mat_date).days / 365.25
                    ages.append(age_years)
                except:
                    pass
        
        avg_age = sum(ages) / len(ages) if ages else 0
        
        # Average km
        km_values = [v.get('km_anuales_promedio', 0) for v in vehicles if v.get('km_anuales_promedio')]
        avg_km = sum(km_values) / len(km_values) if km_values else 0
        
        # Calculate eligibility rate
        eligibility_rate = (total_eligible / total_vehicles * 100) if total_vehicles > 0 else 0
        
        # Combine totals
        total_cae = tra050_data['total_cae'] + tra010_data['total_cae'] + tra020_data['total_cae']
        total_kwh = tra050_data['total_kwh'] + tra010_data['total_kwh'] + tra020_data['total_kwh']
        
        # Average CAE per eligible vehicle
        avg_cae_per_vehicle = total_cae / total_eligible if total_eligible > 0 else 0
        avg_kwh_per_vehicle = total_kwh / total_eligible if total_eligible > 0 else 0
        
        return jsonify({
            'success': True,
            'analytics': {
                'overview': {
                    'total_vehicles': total_vehicles,
                    'total_eligible': total_eligible,
                    'eligibility_rate': round(eligibility_rate, 1),
                    'total_cae_eur': round(total_cae, 2),
                    'total_kwh_savings': round(total_kwh, 2)
                },
                'by_category': serialize_doc(by_category),
                'by_fuel': serialize_doc(by_fuel),
                'tra_measures': {
                    'tra050': {
                        'eligible': tra050_eligible,
                        'eligibility_rate': round((tra050_eligible / total_vehicles * 100) if total_vehicles > 0 else 0, 1),
                        'total_cae_eur': round(tra050_data['total_cae'], 2),
                        'total_kwh_savings': round(tra050_data['total_kwh'], 2),
                        'avg_cae_eur': round(tra050_data['avg_cae'], 2),
                        'avg_kwh_savings': round(tra050_data['avg_kwh'], 2)
                    },
                    'tra010': {
                        'eligible': tra010_eligible,
                        'eligibility_rate': round((tra010_eligible / total_vehicles * 100) if total_vehicles > 0 else 0, 1),
                        'total_cae_eur': round(tra010_data['total_cae'], 2),
                        'total_kwh_savings': round(tra010_data['total_kwh'], 2),
                        'avg_cae_eur': round(tra010_data['avg_cae'], 2),
                        'avg_kwh_savings': round(tra010_data['avg_kwh'], 2)
                    },
                    'tra020': {
                        'eligible': tra020_eligible,
                        'eligibility_rate': round((tra020_eligible / total_vehicles * 100) if total_vehicles > 0 else 0, 1),
                        'total_cae_eur': round(tra020_data['total_cae'], 2),
                        'total_kwh_savings': round(tra020_data['total_kwh'], 2),
                        'avg_cae_eur': round(tra020_data['avg_cae'], 2),
                        'avg_kwh_savings': round(tra020_data['avg_kwh'], 2)
                    },
                    'combined': {
                        'eligible': total_eligible,
                        'total_cae_eur': round(total_cae, 2),
                        'total_kwh_savings': round(total_kwh, 2)
                    }
                },
                'top_performers': all_top,
                'value_distribution': value_ranges,
                'averages': {
                    'cae_per_vehicle': round(avg_cae_per_vehicle, 2),
                    'kwh_per_vehicle': round(avg_kwh_per_vehicle, 2),
                    'km_annual': round(avg_km, 0),
                    'fleet_age_years': round(avg_age, 1)
                }
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tra_fichas', methods=['GET'])
def get_tra_fichas():
    """Get all TRA ficha definitions"""
    try:
        db = get_db()
        fichas = list(db['tra_fichas_catalog'].find({'active': True}))
        
        return jsonify({
            'success': True,
            'count': len(fichas),
            'fichas': serialize_doc(fichas)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tra_fichas/<ficha_code>', methods=['GET'])
def get_tra_ficha(ficha_code):
    """Get specific TRA ficha definition"""
    try:
        db = get_db()
        ficha = db['tra_fichas_catalog'].find_one({'ficha_code': ficha_code.upper()})
        
        if not ficha:
            return jsonify({
                'success': False,
                'error': f'Ficha {ficha_code} not found'
            }), 404
        
        return jsonify({
            'success': True,
            'ficha': serialize_doc(ficha)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/upload', methods=['POST'])
def upload_files():
    """Upload and process multiple DGT PDF files (for mobile)"""
    try:
        # Get USER ID (Firebase UID) from header - DATA LINKED TO USER ACCOUNT!
        user_id = get_user_id()
        if not user_id:
            return jsonify({'success': False, 'error': 'User ID required - please sign in'}), 401
        
        if 'files' not in request.files:
            return jsonify({'success': False, 'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        
        if not files or len(files) == 0:
            return jsonify({'success': False, 'error': 'No files selected'}), 400
        
        # Import processing functions
        from mongodb_setup import (
            extract_vehicle_data_from_pdf,
            calculate_tra050_eligibility,
            calculate_tra010_eligibility,
            calculate_tra020_eligibility
        )
        
        db = get_db()
        upload_dir = '/tmp/cae_uploads'
        os.makedirs(upload_dir, exist_ok=True)
        
        processed_count = 0
        errors = []
        
        for file in files:
            try:
                if not file.filename.endswith('.pdf'):
                    errors.append(f'{file.filename}: Not a PDF')
                    continue
                
                # Save file temporarily
                filepath = os.path.join(upload_dir, file.filename)
                file.save(filepath)
                
                # Process PDF
                vehicle_data = extract_vehicle_data_from_pdf(filepath)
                
                if not vehicle_data or not vehicle_data.get('matricula'):
                    errors.append(f'{file.filename}: Could not extract vehicle data')
                    os.remove(filepath)
                    continue
                
                # Add USER ID to vehicle data (linked to user account!)
                vehicle_data['user_id'] = user_id
                vehicle_data['upload_date'] = datetime.now()
                
                # Calculate all TRA eligibilities
                tra050_eligibility = calculate_tra050_eligibility(vehicle_data)
                tra010_eligibility = calculate_tra010_eligibility(vehicle_data)
                tra020_eligibility = calculate_tra020_eligibility(vehicle_data)
                
                # Save vehicle (linked to USER, not session!)
                db['vehicles'].replace_one(
                    {'matricula': vehicle_data['matricula'], 'user_id': user_id},
                    vehicle_data,
                    upsert=True
                )
                
                # Save TRA050 analysis (linked to USER!)
                tra050_record = {
                    'matricula': vehicle_data['matricula'],
                    'user_id': user_id,
                    'vehicle_ref': vehicle_data,
                    'analysis_date': datetime.now(),
                    **tra050_eligibility
                }
                db['tra050_analysis'].replace_one(
                    {'matricula': vehicle_data['matricula'], 'user_id': user_id},
                    tra050_record,
                    upsert=True
                )
                
                # Save TRA010 analysis (linked to USER!)
                tra010_record = {
                    'matricula': vehicle_data['matricula'],
                    'user_id': user_id,
                    'vehicle_ref': vehicle_data,
                    'analysis_date': datetime.now(),
                    **tra010_eligibility
                }
                db['tra010_analysis'].replace_one(
                    {'matricula': vehicle_data['matricula'], 'user_id': user_id},
                    tra010_record,
                    upsert=True
                )
                
                # Save TRA020 analysis (linked to USER!)
                tra020_record = {
                    'matricula': vehicle_data['matricula'],
                    'user_id': user_id,
                    'vehicle_ref': vehicle_data,
                    'analysis_date': datetime.now(),
                    **tra020_eligibility
                }
                db['tra020_analysis'].replace_one(
                    {'matricula': vehicle_data['matricula'], 'user_id': user_id},
                    tra020_record,
                    upsert=True
                )
                
                # Clean up temp file
                os.remove(filepath)
                processed_count += 1
                
            except Exception as e:
                errors.append(f'{file.filename}: {str(e)}')
                continue
        
        if processed_count == 0:
            return jsonify({
                'success': False,
                'error': 'No files were processed successfully',
                'details': errors
            }), 400
        
        return jsonify({
            'success': True,
            'message': f'Processed {processed_count} file(s) successfully',
            'processed_count': processed_count,
            'errors': errors if errors else []
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/upload-pdf', methods=['POST'])
def upload_pdf():
    """Upload and process a DGT PDF file"""
    try:
        # Get session ID from header
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        # 📊 LOG USER DATA - Maximum information without prompts
        log_user_activity(session_id, 'pdf_upload', request)
        
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not file.filename.endswith('.pdf'):
            return jsonify({'success': False, 'error': 'File must be a PDF'}), 400
        
        # Save file temporarily
        upload_dir = '/tmp/cae_uploads'
        os.makedirs(upload_dir, exist_ok=True)
        filepath = os.path.join(upload_dir, file.filename)
        file.save(filepath)
        
        # Import processing functions
        from mongodb_setup import (
            extract_vehicle_data_from_pdf,
            calculate_tra050_eligibility,
            calculate_tra010_eligibility,
            calculate_tra020_eligibility
        )
        
        # Process PDF
        vehicle_data = extract_vehicle_data_from_pdf(filepath)
        
        if not vehicle_data or not vehicle_data.get('matricula'):
            return jsonify({
                'success': False,
                'error': 'Could not extract vehicle data from PDF'
            }), 400
        
        # Add session_id to vehicle data
        vehicle_data['session_id'] = session_id
        vehicle_data['upload_date'] = datetime.now()
        
        # Calculate TRA050 eligibility
        eligibility_tra050 = calculate_tra050_eligibility(vehicle_data)
        
        # Calculate TRA010 eligibility (Tire Replacement)
        eligibility_tra010 = calculate_tra010_eligibility(vehicle_data)
        
        # Calculate TRA020 eligibility (Telematics System)
        eligibility_tra020 = calculate_tra020_eligibility(vehicle_data)
        
        # Save to database
        db = get_db()
        
        # Insert/update vehicle (with session_id)
        db['vehicles'].replace_one(
            {'matricula': vehicle_data['matricula'], 'session_id': session_id},
            vehicle_data,
            upsert=True
        )
        
        # Insert/update TRA050 analysis (with session_id)
        analysis_record_tra050 = {
            'matricula': vehicle_data['matricula'],
            'session_id': session_id,
            'vehicle_ref': vehicle_data,
            'analysis_date': datetime.now(),
            **eligibility_tra050
        }
        
        db['tra050_analysis'].replace_one(
            {'matricula': vehicle_data['matricula'], 'session_id': session_id},
            analysis_record_tra050,
            upsert=True
        )
        
        # Insert/update TRA010 analysis (with session_id)
        analysis_record_tra010 = {
            'matricula': vehicle_data['matricula'],
            'session_id': session_id,
            'vehicle_ref': vehicle_data,
            'analysis_date': datetime.now(),
            **eligibility_tra010
        }
        
        db['tra010_analysis'].replace_one(
            {'matricula': vehicle_data['matricula'], 'session_id': session_id},
            analysis_record_tra010,
            upsert=True
        )
        
        # Insert/update TRA020 analysis (with session_id)
        analysis_record_tra020 = {
            'matricula': vehicle_data['matricula'],
            'session_id': session_id,
            'vehicle_ref': vehicle_data,
            'analysis_date': datetime.now(),
            **eligibility_tra020
        }
        
        db['tra020_analysis'].replace_one(
            {'matricula': vehicle_data['matricula'], 'session_id': session_id},
            analysis_record_tra020,
            upsert=True
        )
        
        # Clean up temp file
        os.remove(filepath)
        
        # Return results
        return jsonify({
            'success': True,
            'message': 'PDF processed successfully - All TRA measures evaluated',
            'vehicles_added': 1,
            'vehicle': {
                'matricula': vehicle_data['matricula'],
                'marca': vehicle_data.get('marca'),
                'modelo': vehicle_data.get('modelo'),
                'tipo_vehiculo': vehicle_data.get('tipo_vehiculo'),
                'categoria_vehiculo': vehicle_data.get('categoria_vehiculo'),
                'tipo_combustible': vehicle_data.get('tipo_combustible'),
                'fecha_matriculacion': vehicle_data.get('fecha_matriculacion'),
                'bastidor': vehicle_data.get('bastidor'),
                'km_anuales_promedio': vehicle_data.get('km_anuales_promedio'),
                'itv_history': vehicle_data.get('itv_history', [])
            },
            'tra_analysis': {
                'tra050': {
                    'eligible': eligibility_tra050['eligible'],
                    'reasons': eligibility_tra050['reasons'],
                    'estimated_cae_value_eur': eligibility_tra050['estimated_cae_value_eur'],
                    'estimated_kwh_savings': eligibility_tra050['estimated_kwh_savings']
                },
                'tra010': {
                    'eligible': eligibility_tra010['eligible'],
                    'reasons': eligibility_tra010['reasons'],
                    'estimated_cae_value_eur': eligibility_tra010['estimated_cae_value_eur'],
                    'estimated_kwh_savings': eligibility_tra010['estimated_kwh_savings']
                },
                'tra020': {
                    'eligible': eligibility_tra020['eligible'],
                    'reasons': eligibility_tra020['reasons'],
                    'estimated_cae_value_eur': eligibility_tra020['estimated_cae_value_eur'],
                    'estimated_kwh_savings': eligibility_tra020['estimated_kwh_savings']
                }
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/save-pdf-data', methods=['POST', 'OPTIONS'])
def save_pdf_data():
    """
    💾 SAVE CLIENT-SIDE PROCESSED PDF DATA WITH USER ASSOCIATION
    Stores parsed vehicle data from client-side PDF processing
    Associates data with authenticated user email if available
    """
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        # Get request data
        data = request.get_json() or {}
        
        # Extract user authentication data
        user_id = data.get('user_id')
        email = data.get('email')
        display_name = data.get('display_name')
        is_authenticated = data.get('is_authenticated', False)
        
        # Require authentication for data storage
        if not user_id or not is_authenticated:
            return jsonify({'success': False, 'error': 'User authentication required'}), 401
        
        # Extract PDF data
        vehicles = data.get('vehicles', [])
        filename = data.get('filename')
        filesize = data.get('filesize')
        pdf_base64 = data.get('pdf_data')  # Base64 encoded PDF file
        filiacion = data.get('filiacion', 'TRA050')  # Document type (e.g., TRA050)
        session_id = data.get('session_id')  # User session ID
        
        if not vehicles:
            return jsonify({'success': False, 'error': 'No vehicle data provided'}), 400
        
        db = get_db()
        
        # Create a document for each vehicle with user association
        saved_count = 0
        cloud_storage_urls = []  # Track uploaded file URLs
        
        for vehicle in vehicles:
            matricula = vehicle.get('matricula')
            cloud_storage_path = None
            
            # Upload PDF to Cloud Storage if available and data provided
            if CLOUD_STORAGE_ENABLED and storage and pdf_base64 and matricula and session_id and filiacion:
                try:
                    # Convert base64 to bytes
                    import base64
                    if 'base64,' in pdf_base64:
                        pdf_base64 = pdf_base64.split('base64,')[1]
                    pdf_bytes = base64.b64decode(pdf_base64)
                    
                    # Upload to Cloud Storage with NEW schema: company/matricula/fisur/
                    company_name = data.get('company_name', 'AyudasElectricas')  # Get company name from request
                    fisur = filiacion if filiacion in ['TRA010', 'TRA020', 'TRA050'] else 'TRA050'  # Default to TRA050
                    
                    result = storage.upload_document(
                        company_name=company_name,
                        matricula=matricula,
                        fisur=fisur,
                        file_data=pdf_bytes,
                        filename=filename,
                        content_type='application/pdf'
                    )
                    cloud_storage_path = result['storage_path']
                    cloud_storage_urls.append(cloud_storage_path)
                    print(f"📤 PDF uploaded to Cloud Storage: {result['full_path']}")
                except Exception as e:
                    print(f"⚠️ Cloud Storage upload failed: {e}")
                    # Continue with MongoDB storage as fallback
            
            vehicle_record = {
                'upload_timestamp': datetime.now(),
                'filename': filename,
                'filesize': filesize,
                
                # ===== CLOUD STORAGE =====
                'cloud_storage_path': cloud_storage_path,  # gs://spain-dgt/{filiacion}/{session}/{matricula}/dgt/...
                'cloud_storage_enabled': CLOUD_STORAGE_ENABLED,
                
                # ===== AUTHENTICATED USER DATA (PRIMARY KEY!) =====
                'user_id': user_id,  # Firebase UID - this is the primary identifier!
                'email': email,
                'display_name': display_name,
                'is_authenticated': is_authenticated,
                'session_id': session_id,  # User session ID
                'filiacion': filiacion,  # Document type
                
                # ===== VEHICLE DATA =====
                'matricula': matricula,
                'marca': vehicle.get('marca'),
                'modelo': vehicle.get('modelo'),
                'tipo_vehiculo': vehicle.get('tipo_vehiculo', 'Turismo'),
                'kilometros_anuales': vehicle.get('kilometros_anuales', 0),
                'ultima_lectura_km': vehicle.get('ultima_lectura_km', 0),
                'fecha_matriculacion': vehicle.get('fecha_matriculacion'),
                'raw_data': vehicle  # Store complete parsed data
            }
            
            # Save to user_uploads collection (for tracking/history)
            db['user_uploads'].insert_one(vehicle_record.copy())
            
            # CRITICAL: Also save to vehicles collection for dashboard queries!
            db['vehicles'].replace_one(
                {'matricula': vehicle.get('matricula'), 'user_id': user_id},
                vehicle_record,
                upsert=True
            )
            saved_count += 1
        
        # Track this activity
        log_user_activity(user_id, 'pdf_data_saved', request)
        
        return jsonify({
            'success': True,
            'saved_count': saved_count,
            'user_id': user_id,
            'user_email': email,
            'cloud_storage_enabled': CLOUD_STORAGE_ENABLED,
            'cloud_storage_urls': cloud_storage_urls if CLOUD_STORAGE_ENABLED else []
        })
        
    except Exception as e:
        print(f"⚠️ Save PDF data error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# SUPPORTING EVIDENCE UPLOAD ENDPOINT
# ============================================================================

@app.route('/api/evidence/upload', methods=['POST', 'OPTIONS'])
def upload_evidence():
    """
    📸 UPLOAD SUPPORTING EVIDENCE (ANY FILE TYPE)
    Stores captured files with metadata including:
    - session_id: Current user session
    - user_email: User's email address
    - user_id: Firebase user ID
    - filename: Original filename
    - file_type: MIME type (image/*, application/pdf, etc.)
    - matricula: Vehicle license plate
    - document_id: Unique document identifier
    - file_data: Base64 encoded file (any type)
    - analysis: OCR/analysis results
    
    Accepts: Images, PDFs, Word docs, Excel files, etc.
    """
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        # Get request data
        data = request.get_json() or {}
        
        # Extract evidence data
        session_id = data.get('session_id')
        user_email = data.get('user_email')
        user_id = data.get('user_id')
        filename = data.get('filename')
        file_type = data.get('file_type', 'application/octet-stream')
        matricula = data.get('matricula')
        filiacion = data.get('filiacion', 'TRA050')  # Document type
        document_id = data.get('document_id')
        timestamp = data.get('timestamp')
        file_data = data.get('file_data')
        analysis = data.get('analysis')
        
        if not session_id or not file_data:
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        cloud_storage_path = None
        
        # Upload to Cloud Storage if enabled
        if CLOUD_STORAGE_ENABLED and storage and file_data and matricula and session_id and filiacion:
            try:
                # Convert base64 to bytes
                import base64
                if 'base64,' in file_data:
                    file_data_base64 = file_data.split('base64,')[1]
                else:
                    file_data_base64 = file_data
                    
                file_bytes = base64.b64decode(file_data_base64)
                
                # Upload to Cloud Storage with NEW schema: company/matricula/evidence/
                company_name = data.get('company_name', 'AyudasElectricas')  # Get company name from request
                
                result = storage.upload_document(
                    company_name=company_name,
                    matricula=matricula,
                    fisur='evidence',  # Evidence goes in 'evidence' folder
                    file_data=file_bytes,
                    filename=filename,
                    content_type=file_type
                )
                cloud_storage_path = result['storage_path']
                print(f"📸 Evidence uploaded to Cloud Storage: {result['full_path']}")
            except Exception as e:
                print(f"⚠️ Evidence Cloud Storage upload failed: {e}")
                import traceback
                traceback.print_exc()
                # Continue with MongoDB storage as fallback
        
        db = get_db()
        
        # Create evidence record
        evidence_record = {
            'upload_timestamp': datetime.now(),
            'session_id': session_id,
            'user_id': user_id,
            'user_email': user_email,
            'filename': filename,
            'file_type': file_type,
            'matricula': matricula,
            'filiacion': filiacion,  # Document type
            'document_id': document_id,
            'timestamp': timestamp,
            'file_data': file_data,  # Base64 encoded file (any type) - kept as fallback
            'analysis': analysis,
            'file_size': len(file_data) if file_data else 0,
            
            # Cloud Storage integration
            'cloud_storage_path': cloud_storage_path,  # gs://spain-dgt/{filiacion}/{session}/{matricula}/evidence/...
            'cloud_storage_enabled': CLOUD_STORAGE_ENABLED
        }
        
        # Save to supporting_evidence collection
        result = db['supporting_evidence'].insert_one(evidence_record)
        
        # Track this activity
        if user_id:
            log_user_activity(user_id, 'evidence_uploaded', request)
        
        return jsonify({
            'success': True,
            'evidence_id': str(result.inserted_id),
            'session_id': session_id,
            'matricula': matricula,
            'document_id': document_id,
            'cloud_storage_enabled': CLOUD_STORAGE_ENABLED,
            'cloud_storage_path': cloud_storage_path if CLOUD_STORAGE_ENABLED else None
        })
        
    except Exception as e:
        print(f"⚠️ Upload evidence error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/evidence/list', methods=['GET', 'OPTIONS'])
def list_evidence():
    """
    📋 LIST SUPPORTING EVIDENCE
    Retrieves all evidence for a specific session or user
    """
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        # Get query parameters
        session_id = request.args.get('session_id')
        user_id = request.args.get('user_id')
        matricula = request.args.get('matricula')
        
        if not session_id and not user_id:
            return jsonify({'success': False, 'error': 'session_id or user_id required'}), 400
        
        db = get_db()
        
        # Build query
        query = {}
        if session_id:
            query['session_id'] = session_id
        if user_id:
            query['user_id'] = user_id
        if matricula:
            query['matricula'] = matricula
        
        # Retrieve evidence (exclude large file_data in list view)
        evidence_list = list(db['supporting_evidence'].find(
            query,
            {'file_data': 0}  # Exclude base64 file data for performance
        ).sort('upload_timestamp', -1))
        
        return jsonify({
            'success': True,
            'count': len(evidence_list),
            'evidence': json.loads(json_util.dumps(evidence_list))
        })
        
    except Exception as e:
        print(f"⚠️ List evidence error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/evidence/<evidence_id>', methods=['GET', 'OPTIONS'])
def get_evidence(evidence_id):
    """
    🖼️ GET SINGLE EVIDENCE WITH FILE DATA
    Retrieves a specific evidence record including full file data (any type)
    """
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        from bson.objectid import ObjectId
        
        db = get_db()
        
        # Retrieve evidence including image_data
        evidence = db['supporting_evidence'].find_one({'_id': ObjectId(evidence_id)})
        
        if not evidence:
            return jsonify({'success': False, 'error': 'Evidence not found'}), 404
        
        return jsonify({
            'success': True,
            'evidence': json.loads(json_util.dumps(evidence))
        })
        
    except Exception as e:
        print(f"⚠️ Get evidence error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/files/<company_name>/<matricula>', methods=['GET', 'OPTIONS'])
def list_cloud_storage_files(company_name, matricula):
    """
    📁 LIST FILES FROM CLOUD STORAGE (NEW SCHEMA)
    Lists all files for a specific Company/Matricula combination
    Returns files from TRA010, TRA020, TRA050, and evidence folders
    """
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        if not CLOUD_STORAGE_ENABLED or not storage:
            return jsonify({
                'success': False,
                'error': 'Cloud Storage not enabled',
                'cloud_storage_enabled': False
            }), 503
        
        # Get fisur filter from query parameter (optional)
        fisur_filter = request.args.get('fisur')  # TRA010, TRA020, TRA050, evidence, or None for all
        
        files = {
            'TRA010': [],
            'TRA020': [],
            'TRA050': [],
            'evidence': []
        }
        
        # If fisur_filter specified, only list that type
        if fisur_filter:
            fisur_list = [fisur_filter] if fisur_filter in files.keys() else []
        else:
            fisur_list = ['TRA010', 'TRA020', 'TRA050', 'evidence']
        
        # List files for each fisur type
        for fisur in fisur_list:
            try:
                fisur_files = storage.list_files(company_name, matricula, fisur)
                files[fisur] = fisur_files
            except Exception as e:
                print(f"⚠️ Error listing {fisur} files: {e}")
        
        # Calculate total count
        total_count = sum(len(files[k]) for k in files.keys())
        
        return jsonify({
            'success': True,
            'company_name': company_name,
            'matricula': matricula,
            'files': files,
            'total_count': total_count,
            'cloud_storage_enabled': True
        })
        
    except Exception as e:
        print(f"⚠️ List Cloud Storage files error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# STRIPE SUBSCRIPTION ENDPOINTS
# ============================================================================

@app.route('/api/subscription/create-checkout-session', methods=['POST', 'OPTIONS'])
def create_checkout_session():
    """Create a Stripe checkout session for subscription"""
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        data = request.get_json()
        user_email = data.get('email')
        user_id = data.get('user_id')
        plan = data.get('plan', 'premium')  # premium or enterprise
        
        if not user_email or not user_id:
            return jsonify({'success': False, 'error': 'Missing user data'}), 400
        
        # Define pricing based on plan (€25, €49, €99)
        prices = {
            'basic': {
                'monthly': 'price_1SxZorP43VmbpSHaOpoNrp0K',      # €25/month Starter plan
                'annual': 'price_1SxZorP43VmbpSHaXxop1wVV'         # €250/year
            },
            'professional': {
                'monthly': 'price_1SxZosP43VmbpSHa1PdxuPqZ',  # €49/month Professional plan
                'annual': 'price_1SxZosP43VmbpSHaHSPLt3Hw'     # €490/year
            },
            'enterprise': {
                'monthly': 'price_1SxZotP43VmbpSHatKCN6eZV',    # €99/month Premium plan
                'annual': 'price_1SxZotP43VmbpSHaxPimML9S'       # €990/year
            }
        }
        
        billing_period = data.get('billing_period', 'monthly')  # monthly or annual
        price_id = prices.get(plan, {}).get(billing_period)
        
        if not price_id:
            return jsonify({'success': False, 'error': 'Invalid plan or billing period'}), 400
        
        # Create Stripe checkout session
        checkout_session = stripe.checkout.Session.create(
            customer_email=user_email,
            payment_method_types=['card'],
            line_items=[{
                'price': price_id,
                'quantity': 1,
            }],
            mode='subscription',
            success_url=request.host_url + 'subscription-success?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.host_url + 'subscription-cancelled',
            metadata={
                'user_id': user_id,
                'user_email': user_email,
                'plan': plan,
                'billing_period': billing_period
            }
        )
        
        log_user_activity(user_id, 'subscription_checkout_created', request)
        
        return jsonify({
            'success': True,
            'checkout_url': checkout_session.url,
            'session_id': checkout_session.id
        })
        
    except Exception as e:
        print(f"⚠️ Create checkout session error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/subscription/webhook', methods=['POST'])
def stripe_webhook():
    """Handle Stripe webhook events"""
    payload = request.data
    sig_header = request.headers.get('Stripe-Signature')
    webhook_secret = os.getenv('STRIPE_WEBHOOK_SECRET', '')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, webhook_secret
        )
    except ValueError as e:
        print(f"⚠️ Invalid payload: {e}")
        return jsonify({'success': False, 'error': 'Invalid payload'}), 400
    except stripe.error.SignatureVerificationError as e:
        print(f"⚠️ Invalid signature: {e}")
        return jsonify({'success': False, 'error': 'Invalid signature'}), 400
    
    # Handle the event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        handle_successful_payment(session)
    
    elif event['type'] == 'customer.subscription.updated':
        subscription = event['data']['object']
        handle_subscription_updated(subscription)
    
    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        handle_subscription_cancelled(subscription)
    
    elif event['type'] == 'invoice.payment_succeeded':
        invoice = event['data']['object']
        handle_invoice_payment_succeeded(invoice)
    
    elif event['type'] == 'invoice.payment_failed':
        invoice = event['data']['object']
        handle_invoice_payment_failed(invoice)
    
    return jsonify({'success': True})


def handle_successful_payment(session):
    """Handle successful payment"""
    try:
        db = get_db()
        user_id = session['metadata'].get('user_id')
        user_email = session['metadata'].get('user_email')
        plan = session['metadata'].get('plan', 'premium')
        
        # Get subscription details
        subscription_id = session.get('subscription')
        customer_id = session.get('customer')
        
        # Update user subscription in database
        subscription_record = {
            'user_id': user_id,
            'email': user_email,
            'plan': plan,
            'stripe_customer_id': customer_id,
            'stripe_subscription_id': subscription_id,
            'status': 'active',
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        db['subscriptions'].update_one(
            {'user_id': user_id},
            {'$set': subscription_record},
            upsert=True
        )
        
        print(f"✅ Subscription activated for {user_email}")
        
    except Exception as e:
        print(f"⚠️ Handle successful payment error: {e}")
        import traceback
        traceback.print_exc()


def handle_subscription_updated(subscription):
    """Handle subscription update"""
    try:
        db = get_db()
        subscription_id = subscription['id']
        status = subscription['status']
        
        db['subscriptions'].update_one(
            {'stripe_subscription_id': subscription_id},
            {
                '$set': {
                    'status': status,
                    'updated_at': datetime.now()
                }
            }
        )
        
        print(f"✅ Subscription {subscription_id} updated to {status}")
        
    except Exception as e:
        print(f"⚠️ Handle subscription updated error: {e}")


def handle_subscription_cancelled(subscription):
    """Handle subscription cancellation"""
    try:
        db = get_db()
        subscription_id = subscription['id']
        
        db['subscriptions'].update_one(
            {'stripe_subscription_id': subscription_id},
            {
                '$set': {
                    'status': 'cancelled',
                    'cancelled_at': datetime.now(),
                    'updated_at': datetime.now()
                }
            }
        )
        
        print(f"✅ Subscription {subscription_id} cancelled")
        
    except Exception as e:
        print(f"⚠️ Handle subscription cancelled error: {e}")


def handle_invoice_payment_succeeded(invoice):
    """Handle successful invoice payment"""
    try:
        subscription_id = invoice.get('subscription')
        print(f"✅ Invoice payment succeeded for subscription {subscription_id}")
        
    except Exception as e:
        print(f"⚠️ Handle invoice payment succeeded error: {e}")


def handle_invoice_payment_failed(invoice):
    """Handle failed invoice payment"""
    try:
        subscription_id = invoice.get('subscription')
        db = get_db()
        
        db['subscriptions'].update_one(
            {'stripe_subscription_id': subscription_id},
            {
                '$set': {
                    'status': 'payment_failed',
                    'updated_at': datetime.now()
                }
            }
        )
        
        print(f"⚠️ Invoice payment failed for subscription {subscription_id}")
        
    except Exception as e:
        print(f"⚠️ Handle invoice payment failed error: {e}")


@app.route('/api/subscription/status', methods=['GET', 'OPTIONS'])
def get_subscription_status():
    """Get user subscription status"""
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        user_id = request.args.get('user_id')
        
        if not user_id:
            return jsonify({'success': False, 'error': 'Missing user_id'}), 400
        
        db = get_db()
        subscription = db['subscriptions'].find_one({'user_id': user_id})
        
        if subscription:
            return jsonify({
                'success': True,
                'has_subscription': True,
                'plan': subscription.get('plan'),
                'status': subscription.get('status'),
                'is_active': subscription.get('status') == 'active'
            })
        else:
            return jsonify({
                'success': True,
                'has_subscription': False,
                'is_active': False
            })
        
    except Exception as e:
        print(f"⚠️ Get subscription status error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/subscription/cancel', methods=['POST', 'OPTIONS'])
def cancel_subscription():
    """Cancel user subscription"""
    if request.method == 'OPTIONS':
        return jsonify({'status': 'ok'}), 200
    
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        if not user_id:
            return jsonify({'success': False, 'error': 'Missing user_id'}), 400
        
        db = get_db()
        subscription = db['subscriptions'].find_one({'user_id': user_id})
        
        if not subscription:
            return jsonify({'success': False, 'error': 'No subscription found'}), 404
        
        # Cancel subscription in Stripe
        stripe_subscription_id = subscription.get('stripe_subscription_id')
        if stripe_subscription_id:
            stripe.Subscription.modify(
                stripe_subscription_id,
                cancel_at_period_end=True
            )
        
        # Update database
        db['subscriptions'].update_one(
            {'user_id': user_id},
            {
                '$set': {
                    'status': 'cancelling',
                    'cancel_at_period_end': True,
                    'updated_at': datetime.now()
                }
            }
        )
        
        log_user_activity(user_id, 'subscription_cancelled', request)
        
        return jsonify({
            'success': True,
            'message': 'Subscription will be cancelled at the end of the billing period'
        })
        
    except Exception as e:
        print(f"⚠️ Cancel subscription error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/migrate-session', methods=['POST', 'OPTIONS'])
def migrate_session():
    """
    Migrate anonymous session data to authenticated user account
    When a user signs in, all their previous anonymous uploads should be linked to their account
    """
    if request.method == 'OPTIONS':
        return '', 200
    
    try:
        data = request.get_json()
        old_session_id = data.get('old_session_id')
        new_session_id = data.get('new_session_id')
        user_email = data.get('user_email')
        
        if not old_session_id or not new_session_id:
            return jsonify({'success': False, 'error': 'Both old and new session IDs required'}), 400
        
        # Don't migrate if they're the same
        if old_session_id == new_session_id:
            return jsonify({'success': True, 'message': 'Session IDs are the same, no migration needed', 'vehicles_migrated': 0})
        
        db = get_db()
        
        # Migrate vehicles collection
        vehicles_result = db['vehicles'].update_many(
            {'session_id': old_session_id},
            {'$set': {'session_id': new_session_id, 'user_email': user_email, 'migrated_at': datetime.now()}}
        )
        
        # Migrate tra050_analysis collection
        tra050_result = db['tra050_analysis'].update_many(
            {'session_id': old_session_id},
            {'$set': {'session_id': new_session_id, 'user_email': user_email, 'migrated_at': datetime.now()}}
        )
        
        # Migrate tra010_analysis collection
        tra010_result = db['tra010_analysis'].update_many(
            {'session_id': old_session_id},
            {'$set': {'session_id': new_session_id, 'user_email': user_email, 'migrated_at': datetime.now()}}
        )
        
        # Migrate tra020_analysis collection
        tra020_result = db['tra020_analysis'].update_many(
            {'session_id': old_session_id},
            {'$set': {'session_id': new_session_id, 'user_email': user_email, 'migrated_at': datetime.now()}}
        )
        
        # Migrate tra_fichas collection
        fichas_result = db['tra_fichas'].update_many(
            {'session_id': old_session_id},
            {'$set': {'session_id': new_session_id, 'user_email': user_email, 'migrated_at': datetime.now()}}
        )
        
        total_migrated = (
            vehicles_result.modified_count +
            tra050_result.modified_count +
            tra010_result.modified_count +
            tra020_result.modified_count +
            fichas_result.modified_count
        )
        
        print(f"✅ Session migrated: {old_session_id} -> {new_session_id}")
        print(f"   User: {user_email}")
        print(f"   Vehicles: {vehicles_result.modified_count}")
        print(f"   TRA050: {tra050_result.modified_count}")
        print(f"   TRA010: {tra010_result.modified_count}")
        print(f"   TRA020: {tra020_result.modified_count}")
        print(f"   Fichas: {fichas_result.modified_count}")
        print(f"   Total records: {total_migrated}")
        
        return jsonify({
            'success': True,
            'message': 'Session data migrated successfully',
            'vehicles_migrated': vehicles_result.modified_count,
            'tra050_migrated': tra050_result.modified_count,
            'tra010_migrated': tra010_result.modified_count,
            'tra020_migrated': tra020_result.modified_count,
            'fichas_migrated': fichas_result.modified_count,
            'total_records': total_migrated,
            'old_session_id': old_session_id,
            'new_session_id': new_session_id
        })
        
    except Exception as e:
        print(f"❌ Migration error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    print("🚀 CAE Calculator REST API Server")
    print("=" * 70)
    print(f"📊 Database: {DB_NAME}")
    print(f"🌐 Endpoints available:")
    print(f"   GET  /api/health                           - Health check")
    print(f"   GET  /api/summary                          - Fleet summary")
    print(f"   GET  /api/vehicles                         - All vehicles")
    print(f"   GET  /api/vehicles/<matricula>             - Specific vehicle")
    print(f"   GET  /api/tra050/eligible                  - Eligible vehicles")
    print(f"   GET  /api/tra050/not-eligible              - Not eligible vehicles")
    print(f"   GET  /api/tra050/top-opportunities         - Top opportunities")
    print(f"   GET  /api/tra_fichas                       - TRA ficha catalog")
    print(f"   GET  /api/tra_fichas/<code>                - Specific ficha")
    print(f"   POST /api/track                            - Track user activity")
    print(f"   POST /api/save-pdf-data                    - Save PDF upload data")
    print(f"   ")
    print(f"💳 Stripe Subscription Endpoints:")
    print(f"   POST /api/subscription/create-checkout-session  - Create checkout")
    print(f"   POST /api/subscription/webhook             - Stripe webhook handler")
    print(f"   GET  /api/subscription/status              - Get subscription status")
    print(f"   POST /api/subscription/cancel              - Cancel subscription")
    print("=" * 70)
    print(f"\n🔗 Server starting on http://0.0.0.0:5000")
    print(f"📝 CORS enabled for cross-origin requests")
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=True)
