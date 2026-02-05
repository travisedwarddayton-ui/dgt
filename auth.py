#!/usr/bin/env python3
"""
Authentication and User Management Module
Handles user registration, login, and session management
"""

from pymongo import MongoClient
from datetime import datetime, timedelta
import hashlib
import secrets
import re

MONGO_URI = "REDACTED_DB_URL"
DB_NAME = "cae_spain"

def get_db():
    """Get database connection"""
    client = MongoClient(MONGO_URI, tlsAllowInvalidCertificates=True)
    return client[DB_NAME]

def hash_password(password: str, salt: str = None) -> tuple:
    """Hash password with salt"""
    if salt is None:
        salt = secrets.token_hex(32)
    
    # Use SHA256 for password hashing
    pwd_hash = hashlib.sha256(f"{password}{salt}".encode()).hexdigest()
    return pwd_hash, salt

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def create_user(email: str, password: str, full_name: str = None) -> dict:
    """
    Create new user account
    
    Args:
        email: User email address
        password: User password (will be hashed)
        full_name: Optional full name
    
    Returns:
        dict with success status and user data or error
    """
    try:
        db = get_db()
        users_col = db['users']
        
        # Validate email
        email = email.lower().strip()
        if not validate_email(email):
            return {'success': False, 'error': 'Invalid email format'}
        
        # Check if user already exists
        if users_col.find_one({'email': email}):
            return {'success': False, 'error': 'User already exists'}
        
        # Hash password
        pwd_hash, salt = hash_password(password)
        
        # Create user document
        user_doc = {
            'email': email,
            'password_hash': pwd_hash,
            'salt': salt,
            'full_name': full_name,
            'created_at': datetime.now(),
            'last_login': None,
            'is_active': True,
            'role': 'user',
            'settings': {
                'notifications': True,
                'language': 'es'
            }
        }
        
        # Insert user
        result = users_col.insert_one(user_doc)
        
        return {
            'success': True,
            'user_id': str(result.inserted_id),
            'email': email,
            'full_name': full_name
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def authenticate_user(email: str, password: str) -> dict:
    """
    Authenticate user with email and password
    
    Args:
        email: User email
        password: User password
    
    Returns:
        dict with success status and user data or error
    """
    try:
        db = get_db()
        users_col = db['users']
        sessions_col = db['sessions']
        
        # Find user
        email = email.lower().strip()
        user = users_col.find_one({'email': email})
        
        if not user:
            return {'success': False, 'error': 'Invalid email or password'}
        
        # Check if user is active
        if not user.get('is_active', True):
            return {'success': False, 'error': 'Account is disabled'}
        
        # Verify password
        pwd_hash, _ = hash_password(password, user['salt'])
        if pwd_hash != user['password_hash']:
            return {'success': False, 'error': 'Invalid email or password'}
        
        # Create session token
        session_token = secrets.token_urlsafe(32)
        session_doc = {
            'session_token': session_token,
            'user_email': email,
            'created_at': datetime.now(),
            'expires_at': datetime.now() + timedelta(days=30),
            'is_active': True
        }
        
        sessions_col.insert_one(session_doc)
        
        # Update last login
        users_col.update_one(
            {'email': email},
            {'$set': {'last_login': datetime.now()}}
        )
        
        return {
            'success': True,
            'session_token': session_token,
            'email': email,
            'full_name': user.get('full_name'),
            'role': user.get('role', 'user')
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def validate_session(session_token: str) -> dict:
    """
    Validate session token and return user data
    
    Args:
        session_token: Session token from request
    
    Returns:
        dict with success status and user data or error
    """
    try:
        db = get_db()
        sessions_col = db['sessions']
        users_col = db['users']
        
        # Find session
        session = sessions_col.find_one({
            'session_token': session_token,
            'is_active': True
        })
        
        if not session:
            return {'success': False, 'error': 'Invalid session'}
        
        # Check expiration
        if session['expires_at'] < datetime.now():
            sessions_col.update_one(
                {'session_token': session_token},
                {'$set': {'is_active': False}}
            )
            return {'success': False, 'error': 'Session expired'}
        
        # Get user data
        user = users_col.find_one({'email': session['user_email']})
        
        if not user or not user.get('is_active', True):
            return {'success': False, 'error': 'User not found or inactive'}
        
        return {
            'success': True,
            'email': user['email'],
            'full_name': user.get('full_name'),
            'role': user.get('role', 'user')
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def logout_user(session_token: str) -> dict:
    """
    Logout user by invalidating session
    
    Args:
        session_token: Session token to invalidate
    
    Returns:
        dict with success status
    """
    try:
        db = get_db()
        sessions_col = db['sessions']
        
        result = sessions_col.update_one(
            {'session_token': session_token},
            {'$set': {'is_active': False}}
        )
        
        return {
            'success': True,
            'message': 'Logged out successfully'
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e)}

def setup_users_collection():
    """
    Create users and sessions collections with proper indexes
    """
    try:
        db = get_db()
        
        # Create users collection
        if 'users' not in db.list_collection_names():
            db.create_collection('users')
        
        users_col = db['users']
        
        # Create indexes
        users_col.create_index('email', unique=True)
        users_col.create_index('created_at')
        users_col.create_index('is_active')
        
        print("✅ Users collection created with indexes")
        
        # Create sessions collection
        if 'sessions' not in db.list_collection_names():
            db.create_collection('sessions')
        
        sessions_col = db['sessions']
        
        # Create indexes
        sessions_col.create_index('session_token', unique=True)
        sessions_col.create_index('user_email')
        sessions_col.create_index('expires_at')
        sessions_col.create_index('is_active')
        
        print("✅ Sessions collection created with indexes")
        
        # Update existing collections to include user_email field
        for col_name in ['vehicles', 'tra050_analysis', 'tra010_analysis', 'tra020_analysis']:
            col = db[col_name]
            col.create_index('user_email')
            print(f"✅ Added user_email index to {col_name}")
        
        return {'success': True}
        
    except Exception as e:
        print(f"❌ Error setting up collections: {e}")
        return {'success': False, 'error': str(e)}

if __name__ == '__main__':
    # Setup collections
    print("🔧 Setting up authentication collections...")
    setup_users_collection()
    print("\n✅ Authentication system ready!")
