"""
Flask application factory.
Creates and configures the Flask application instance.
"""

from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.extensions import init_db
from app.routes import auth_bp, game_bp
from app.utils.errors import register_error_handlers


def create_app(config_class=Config):
    """
    Application factory function.
    
    Args:
        config_class: Configuration class to use
        
    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize CORS
    origins = app.config.get('CORS_ORIGINS', '*')
    CORS(app, origins=origins, supports_credentials=True)
    
    # Initialize database
    init_db(app)
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(game_bp, url_prefix='/api/game')
    
    # Register error handlers
    register_error_handlers(app)
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        return {'status': 'healthy'}, 200
    
    return app
