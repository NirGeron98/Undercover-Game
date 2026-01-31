"""Route blueprints for the API."""

from app.routes.auth import auth_bp
from app.routes.game import game_bp

__all__ = ['auth_bp', 'game_bp']
