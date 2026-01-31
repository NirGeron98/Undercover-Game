"""
Game routes.
Handles game creation, card reveal, and start player endpoints.
"""

from flask import Blueprint, request, jsonify, g

from app.services.game_service import GameService
from app.models.schemas import validate_game_start_input
from app.utils.decorators import jwt_required
from app.utils.errors import ValidationError

game_bp = Blueprint('game', __name__)


@game_bp.route('/start', methods=['POST'])
@jwt_required
def start_game():
    """
    Create a new game.
    
    Request body:
        {
            "playersCount": int (3-20),
            "impostersCount": int (1 to floor(playersCount/2)),
            "language": "he" | "en"
        }
    
    Response:
        {
            "gameId": "string",
            "playersCount": int
        }
    """
    data = request.get_json()
    validated = validate_game_start_input(data)
    
    result = GameService.create_game(
        user_id=g.user_id,
        players_count=validated['playersCount'],
        imposters_count=validated['impostersCount'],
        language=validated['language']
    )
    
    return jsonify(result), 201


@game_bp.route('/<game_id>/card/<int:player_number>', methods=['GET'])
@jwt_required
def get_player_card(game_id: str, player_number: int):
    """
    Get the card (word/hint) for a specific player.
    
    Path parameters:
        game_id: Game's MongoDB ObjectId
        player_number: Player number (1 to playersCount)
    
    Response:
        {
            "playerNumber": int,
            "role": "citizen" | "imposter",
            "text": "string",
            "language": "he" | "en"
        }
    """
    result = GameService.get_player_card(
        game_id=game_id,
        user_id=g.user_id,
        player_number=player_number
    )
    
    return jsonify(result), 200


@game_bp.route('/<game_id>/start-player', methods=['GET'])
@jwt_required
def get_start_player(game_id: str):
    """
    Get the randomly selected start player for a game.
    
    Path parameters:
        game_id: Game's MongoDB ObjectId
    
    Response:
        {
            "startPlayer": int
        }
    """
    result = GameService.get_start_player(
        game_id=game_id,
        user_id=g.user_id
    )
    
    return jsonify(result), 200


@game_bp.route('/<game_id>/finish', methods=['POST'])
@jwt_required
def finish_game(game_id: str):
    """
    Mark a game as finished.
    
    Path parameters:
        game_id: Game's MongoDB ObjectId
    
    Response:
        {
            "success": true
        }
    """
    result = GameService.finish_game(
        game_id=game_id,
        user_id=g.user_id
    )
    
    return jsonify(result), 200
