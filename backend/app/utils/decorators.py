"""
Route decorators for authentication and authorization.
"""

from functools import wraps
from flask import request, g
import jwt

from app.utils.jwt_utils import decode_token
from app.utils.errors import AuthenticationError


def jwt_required(f):
    """
    Decorator to require valid JWT authentication.
    
    Extracts and validates JWT from Authorization header.
    Sets g.user_id and g.username on success.
    
    Usage:
        @app.route('/protected')
        @jwt_required
        def protected_route():
            user_id = g.user_id
            return {'message': 'authenticated'}
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            raise AuthenticationError('Missing Authorization header')
        
        # Expect format: "Bearer <token>"
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            raise AuthenticationError('Invalid Authorization header format. Expected: Bearer <token>')
        
        token = parts[1]
        
        try:
            payload = decode_token(token)
            g.user_id = payload['sub']
            g.username = payload['username']
        except jwt.ExpiredSignatureError:
            raise AuthenticationError('Token has expired')
        except jwt.InvalidTokenError as e:
            raise AuthenticationError(f'Invalid token: {str(e)}')
        
        return f(*args, **kwargs)
    
    return decorated
