"""
Validation schemas for API inputs.
Provides validation functions for request payloads.
"""

from flask import current_app
from app.utils.errors import ValidationError


def validate_game_start_input(data: dict) -> dict:
    """
    Validate game start input.
    
    Args:
        data: Request JSON data
        
    Returns:
        Validated data dictionary
        
    Raises:
        ValidationError: If validation fails
    """
    if not data:
        raise ValidationError('Request body is required')
    
    players_count = data.get('playersCount')
    imposters_count = data.get('impostersCount')
    language = data.get('language', current_app.config['DEFAULT_LANGUAGE'])
    
    min_players = current_app.config['MIN_PLAYERS']
    max_players = current_app.config['MAX_PLAYERS']
    supported_languages = current_app.config['SUPPORTED_LANGUAGES']
    
    # Validate playersCount
    if players_count is None:
        raise ValidationError('playersCount is required')
    
    try:
        players_count = int(players_count)
    except (TypeError, ValueError):
        raise ValidationError('playersCount must be an integer')
    
    if players_count < min_players or players_count > max_players:
        raise ValidationError(f'playersCount must be between {min_players} and {max_players}')
    
    # Validate impostersCount
    if imposters_count is None:
        raise ValidationError('impostersCount is required')
    
    try:
        imposters_count = int(imposters_count)
    except (TypeError, ValueError):
        raise ValidationError('impostersCount must be an integer')
    
    max_imposters = players_count // 2
    if imposters_count < 1:
        raise ValidationError('impostersCount must be at least 1')
    
    if imposters_count > max_imposters:
        raise ValidationError(f'impostersCount must be at most {max_imposters} for {players_count} players')
    
    # Validate language
    if language not in supported_languages:
        raise ValidationError(f'Language must be one of: {", ".join(supported_languages)}')
    
    return {
        'playersCount': players_count,
        'impostersCount': imposters_count,
        'language': language
    }
