"""
JWT token utilities for authentication.
Provides functions for creating and decoding JWT tokens.
"""

import jwt
from datetime import datetime, timedelta, timezone
from flask import current_app


def create_token(user_id: str, google_id: str, email: str) -> str:
    """
    Create a JWT access token.
    
    Args:
        user_id: User's MongoDB ObjectId as string
        google_id: User's Google ID (sub claim from Google)
        email: User's email address
        
    Returns:
        Encoded JWT token string
    """
    expiration_hours = current_app.config.get('JWT_EXPIRATION_HOURS', 24)
    secret = current_app.config['JWT_SECRET']
    
    payload = {
        'sub': user_id,
        'googleId': google_id,
        'email': email,
        'iat': datetime.now(timezone.utc),
        'exp': datetime.now(timezone.utc) + timedelta(hours=expiration_hours)
    }
    
    return jwt.encode(payload, secret, algorithm='HS256')


def decode_token(token: str) -> dict:
    """
    Decode and validate a JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded payload dictionary
        
    Raises:
        jwt.ExpiredSignatureError: If token has expired
        jwt.InvalidTokenError: If token is invalid
    """
    secret = current_app.config['JWT_SECRET']
    return jwt.decode(token, secret, algorithms=['HS256'])
