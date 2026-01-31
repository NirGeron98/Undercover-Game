"""
Authentication routes.
Handles Google OAuth authentication.
"""

from flask import Blueprint, request, jsonify

from app.services.auth_service import AuthService
from app.utils.errors import ValidationError

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/google', methods=['POST'])
def google_auth():
    """
    Authenticate with Google OAuth.
    
    Request body:
        {
            "id_token": "string" (Google ID token)
        }
    
    Response:
        {
            "accessToken": "string",
            "user": {
                "id": "string",
                "name": "string",
                "email": "string",
                "picture": "string",
                "defaultLanguage": "he" | "en"
            }
        }
    """
    data = request.get_json()
    
    if not data:
        raise ValidationError('Request body is required')
    
    id_token = data.get('id_token')
    
    if not id_token:
        raise ValidationError('id_token is required')
    
    result = AuthService.authenticate_with_google(id_token)
    
    return jsonify(result), 200
