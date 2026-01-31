"""
Authentication service.
Handles Google OAuth authentication and user management.
"""

from datetime import datetime, timezone
from bson import ObjectId
from google.oauth2 import id_token
from google.auth.transport import requests
from flask import current_app

from app.extensions import get_db
from app.utils.jwt_utils import create_token
from app.utils.errors import AuthenticationError


class AuthService:
    """Service for Google OAuth authentication operations."""
    
    @staticmethod
    def verify_google_token(token: str) -> dict:
        """
        Verify a Google ID token and extract user info.
        
        Args:
            token: Google ID token from client
            
        Returns:
            Dictionary with user info from Google
            
        Raises:
            AuthenticationError: If token is invalid
        """
        client_id = current_app.config.get('GOOGLE_CLIENT_ID')
        
        if not client_id:
            raise AuthenticationError('Google OAuth not configured')
        
        try:
            # Verify the token with Google's servers
            idinfo = id_token.verify_oauth2_token(
                token,
                requests.Request(),
                client_id
            )
            
            # Verify the issuer
            if idinfo['iss'] not in ['accounts.google.com', 'https://accounts.google.com']:
                raise AuthenticationError('Invalid token issuer')
            
            # Verify the audience matches our client ID
            if idinfo['aud'] != client_id:
                raise AuthenticationError('Invalid token audience')
            
            return {
                'google_id': idinfo['sub'],
                'email': idinfo.get('email', ''),
                'name': idinfo.get('name', ''),
                'picture': idinfo.get('picture', '')
            }
            
        except ValueError as e:
            raise AuthenticationError(f'Invalid Google token: {str(e)}')
    
    @staticmethod
    def authenticate_with_google(google_token: str) -> dict:
        """
        Authenticate a user with Google OAuth.
        
        Creates a new user if one doesn't exist with the Google ID.
        
        Args:
            google_token: Google ID token from client
            
        Returns:
            Dictionary with accessToken and user info
        """
        # Verify the Google token
        google_info = AuthService.verify_google_token(google_token)
        
        db = get_db()
        
        # Find existing user by Google ID
        user = db.users.find_one({'googleId': google_info['google_id']})
        
        if user:
            # Update user info from Google (name, picture might change)
            db.users.update_one(
                {'_id': user['_id']},
                {
                    '$set': {
                        'name': google_info['name'],
                        'picture': google_info['picture'],
                        'email': google_info['email'],
                        'lastLoginAt': datetime.now(timezone.utc)
                    }
                }
            )
            user_id = str(user['_id'])
            default_language = user.get('defaultLanguage', 'he')
        else:
            # Create new user
            user_doc = {
                'googleId': google_info['google_id'],
                'email': google_info['email'],
                'name': google_info['name'],
                'picture': google_info['picture'],
                'defaultLanguage': 'he',
                'createdAt': datetime.now(timezone.utc),
                'lastLoginAt': datetime.now(timezone.utc)
            }
            
            result = db.users.insert_one(user_doc)
            user_id = str(result.inserted_id)
            default_language = 'he'
        
        # Generate JWT token
        access_token = create_token(
            user_id=user_id,
            google_id=google_info['google_id'],
            email=google_info['email']
        )
        
        return {
            'accessToken': access_token,
            'user': {
                'id': user_id,
                'name': google_info['name'],
                'email': google_info['email'],
                'picture': google_info['picture'],
                'defaultLanguage': default_language
            }
        }
    
    @staticmethod
    def get_user_by_id(user_id: str) -> dict:
        """
        Get user by ID.
        
        Args:
            user_id: User's MongoDB ObjectId as string
            
        Returns:
            User document or None
        """
        db = get_db()
        try:
            user = db.users.find_one({'_id': ObjectId(user_id)})
            if user:
                return {
                    'id': str(user['_id']),
                    'googleId': user.get('googleId'),
                    'email': user.get('email', ''),
                    'name': user.get('name', ''),
                    'picture': user.get('picture', ''),
                    'defaultLanguage': user.get('defaultLanguage', 'he')
                }
            return None
        except Exception:
            return None
    
    @staticmethod
    def update_user_language(user_id: str, language: str) -> bool:
        """
        Update user's default language.
        
        Args:
            user_id: User's MongoDB ObjectId as string
            language: New language preference
            
        Returns:
            True if updated successfully
        """
        db = get_db()
        try:
            result = db.users.update_one(
                {'_id': ObjectId(user_id)},
                {'$set': {'defaultLanguage': language}}
            )
            return result.modified_count > 0
        except Exception:
            return False
