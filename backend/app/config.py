"""
Application configuration management.
Loads settings from environment variables with sensible defaults.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class."""
    
    # MongoDB
    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/undercover')
    
    # JWT
    JWT_SECRET = os.getenv('JWT_SECRET', 'dev-secret-change-in-production')
    JWT_EXPIRATION_HOURS = int(os.getenv('JWT_EXPIRATION_HOURS', '24'))
    
    # Google OAuth
    GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID', '')
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    
    # Flask
    DEBUG = os.getenv('FLASK_DEBUG', '0') == '1'
    
    # Game constraints
    MIN_PLAYERS = 3
    MAX_PLAYERS = 20
    
    # Supported languages
    SUPPORTED_LANGUAGES = ['he', 'en']
    DEFAULT_LANGUAGE = 'he'


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
