"""
Game service.
Handles game creation, role assignment, and game state management.
"""

import secrets
from datetime import datetime, timezone
from typing import List, Dict
from bson import ObjectId

from app.extensions import get_db
from app.services.word_service import WordService
from app.utils.errors import NotFoundError, ForbiddenError, ValidationError


class GameService:
    """Service for game operations."""
    
    # Use cryptographically secure random for fair game mechanics
    _random = secrets.SystemRandom()
    
    @classmethod
    def create_game(cls, user_id: str, players_count: int, imposters_count: int, language: str) -> dict:
        """
        Create a new game with word selection and role assignment.
        
        Args:
            user_id: User's MongoDB ObjectId as string
            players_count: Number of players (3-20)
            imposters_count: Number of imposters (1 to floor(players_count/2))
            language: Game language ('he' or 'en')
            
        Returns:
            Dictionary with gameId and playersCount
            
        Raises:
            ValueError: If word selection fails
        """
        db = get_db()
        user_oid = ObjectId(user_id)
        
        # Select word and hint for this game
        word, chosen_hint_index = WordService.select_word_for_user(user_id, language)
        
        # Assign roles - select which player numbers are imposters
        player_numbers = list(range(1, players_count + 1))
        imposter_numbers = set(cls._random.sample(player_numbers, imposters_count))
        
        # Build roles array
        roles = []
        for player_num in player_numbers:
            role = 'imposter' if player_num in imposter_numbers else 'citizen'
            roles.append({
                'playerNumber': player_num,
                'role': role
            })
        
        # Select random start player
        start_player = cls._random.randint(1, players_count)
        
        # Create game document
        game_doc = {
            'userId': user_oid,
            'language': language,
            'playersCount': players_count,
            'impostersCount': imposters_count,
            'wordId': word['_id'],
            'chosenHintIndex': chosen_hint_index,
            'startPlayer': start_player,
            'roles': roles,
            'status': 'created',
            'createdAt': datetime.now(timezone.utc)
        }
        
        result = db.games.insert_one(game_doc)
        game_id = str(result.inserted_id)
        
        return {
            'gameId': game_id,
            'playersCount': players_count
        }
    
    @classmethod
    def get_game(cls, game_id: str, user_id: str) -> dict:
        """
        Get a game by ID, ensuring it belongs to the user.
        
        Args:
            game_id: Game's MongoDB ObjectId as string
            user_id: User's MongoDB ObjectId as string
            
        Returns:
            Game document
            
        Raises:
            NotFoundError: If game not found
            ForbiddenError: If game doesn't belong to user
        """
        db = get_db()
        
        try:
            game = db.games.find_one({'_id': ObjectId(game_id)})
        except Exception:
            raise NotFoundError('Game not found')
        
        if not game:
            raise NotFoundError('Game not found')
        
        if str(game['userId']) != user_id:
            raise ForbiddenError('You do not have access to this game')
        
        return game
    
    @classmethod
    def get_player_card(cls, game_id: str, user_id: str, player_number: int) -> dict:
        """
        Get the card (word/hint) for a specific player.
        
        Args:
            game_id: Game's MongoDB ObjectId as string
            user_id: User's MongoDB ObjectId as string
            player_number: Player number (1 to playersCount)
            
        Returns:
            Dictionary with playerNumber, role, text, and language
            
        Raises:
            NotFoundError: If game or player not found
            ForbiddenError: If game doesn't belong to user
            ValidationError: If player number is invalid
        """
        game = cls.get_game(game_id, user_id)
        
        # Validate player number
        if player_number < 1 or player_number > game['playersCount']:
            raise ValidationError(f'Player number must be between 1 and {game["playersCount"]}')
        
        # Find player's role
        player_role = None
        for role_entry in game['roles']:
            if role_entry['playerNumber'] == player_number:
                player_role = role_entry['role']
                break
        
        if not player_role:
            raise NotFoundError(f'Player {player_number} not found in game')
        
        # Get the word document
        word = WordService.get_word_by_id(str(game['wordId']))
        if not word:
            raise NotFoundError('Game word not found')
        
        # Determine text based on role
        if player_role == 'citizen':
            text = word['word']
        else:
            # Imposter gets the hint
            hint_index = game['chosenHintIndex']
            hints = word.get('hints', [])
            if hint_index < len(hints):
                text = hints[hint_index]
            else:
                # Fallback - should not happen with proper data
                text = hints[0] if hints else 'ERROR'
        
        # Update game status to reveal phase if not already
        db = get_db()
        if game['status'] == 'created':
            db.games.update_one(
                {'_id': ObjectId(game_id)},
                {'$set': {'status': 'reveal'}}
            )
        
        return {
            'playerNumber': player_number,
            'role': player_role,
            'text': text,
            'language': game['language']
        }
    
    @classmethod
    def get_start_player(cls, game_id: str, user_id: str) -> dict:
        """
        Get the randomly selected start player for a game.
        
        Args:
            game_id: Game's MongoDB ObjectId as string
            user_id: User's MongoDB ObjectId as string
            
        Returns:
            Dictionary with startPlayer number
            
        Raises:
            NotFoundError: If game not found
            ForbiddenError: If game doesn't belong to user
        """
        game = cls.get_game(game_id, user_id)
        
        # Update game status to started
        db = get_db()
        if game['status'] in ['created', 'reveal']:
            db.games.update_one(
                {'_id': ObjectId(game_id)},
                {'$set': {'status': 'started'}}
            )
        
        return {
            'startPlayer': game['startPlayer']
        }
    
    @classmethod
    def finish_game(cls, game_id: str, user_id: str) -> dict:
        """
        Mark a game as finished.
        
        Args:
            game_id: Game's MongoDB ObjectId as string
            user_id: User's MongoDB ObjectId as string
            
        Returns:
            Dictionary with success status
        """
        game = cls.get_game(game_id, user_id)
        
        db = get_db()
        db.games.update_one(
            {'_id': ObjectId(game_id)},
            {'$set': {'status': 'finished'}}
        )
        
        return {'success': True}
