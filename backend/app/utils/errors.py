"""
Custom exception classes and error handlers.
Provides consistent error responses across the API.
"""

from flask import jsonify


class APIError(Exception):
    """Base exception for API errors."""
    
    status_code = 500
    
    def __init__(self, message: str, status_code: int = None, payload: dict = None):
        super().__init__()
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        self.payload = payload
    
    def to_dict(self) -> dict:
        """Convert exception to dictionary for JSON response."""
        rv = dict(self.payload or ())
        rv['error'] = self.message
        rv['status'] = self.status_code
        return rv


class ValidationError(APIError):
    """Exception for validation errors (400)."""
    status_code = 400


class AuthenticationError(APIError):
    """Exception for authentication errors (401)."""
    status_code = 401


class ForbiddenError(APIError):
    """Exception for authorization errors (403)."""
    status_code = 403


class NotFoundError(APIError):
    """Exception for not found errors (404)."""
    status_code = 404


class ConflictError(APIError):
    """Exception for conflict errors (409)."""
    status_code = 409


def register_error_handlers(app):
    """
    Register error handlers for the Flask application.
    
    Args:
        app: Flask application instance
    """
    
    @app.errorhandler(APIError)
    def handle_api_error(error):
        """Handle custom API errors."""
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response
    
    @app.errorhandler(400)
    def handle_bad_request(error):
        """Handle 400 Bad Request errors."""
        return jsonify({
            'error': 'Bad request',
            'status': 400
        }), 400
    
    @app.errorhandler(404)
    def handle_not_found(error):
        """Handle 404 Not Found errors."""
        return jsonify({
            'error': 'Resource not found',
            'status': 404
        }), 404
    
    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        """Handle 405 Method Not Allowed errors."""
        return jsonify({
            'error': 'Method not allowed',
            'status': 405
        }), 405
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        """Handle 500 Internal Server errors."""
        app.logger.error(f'Internal server error: {error}')
        return jsonify({
            'error': 'Internal server error',
            'status': 500
        }), 500
