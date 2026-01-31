"""
Word service.
Handles word selection and hint tracking per user.
Implements the word/hint exhaustion logic.
"""

import secrets
from datetime import datetime, timezone
from typing import Tuple, List
from bson import ObjectId

from app.extensions import get_db


class WordService:
    """Service for word and hint management."""
    
    # Use cryptographically secure random for game fairness
    _random = secrets.SystemRandom()
    
    @classmethod
    def select_word_for_user(cls, user_id: str, language: str) -> Tuple[dict, int]:
        """
        Select a word for a user and choose a hint index.
        
        Implements the word exhaustion logic:
        1. Find an active word the user hasn't used yet
        2. If all words are exhausted, reset user's word state
        3. Select a hint index from remaining hints
        4. If all hints are exhausted for that word, reset hint indexes
        
        Args:
            user_id: User's MongoDB ObjectId as string
            language: Game language ('he' or 'en')
            
        Returns:
            Tuple of (word document, chosen hint index)
            
        Raises:
            ValueError: If no words are available for the language
        """
        db = get_db()
        user_oid = ObjectId(user_id)
        
        # Get all word IDs this user has already used for this language
        used_states = list(db.user_word_state.find({
            'userId': user_oid,
            'language': language,
            'wordUsed': True
        }, {'wordId': 1}))
        
        used_word_ids = [state['wordId'] for state in used_states]
        
        # Find an active word that hasn't been used yet
        word = db.words.find_one({
            'language': language,
            'active': True,
            '_id': {'$nin': used_word_ids}
        })
        
        # If no unused words, reset all user word state for this language
        if not word:
            db.user_word_state.delete_many({
                'userId': user_oid,
                'language': language
            })
            
            # Now find any active word
            word = db.words.find_one({
                'language': language,
                'active': True
            })
        
        if not word:
            raise ValueError(f'No words available for language: {language}')
        
        # Get or create user_word_state for this word
        word_id = word['_id']
        hints = word.get('hints', [])
        num_hints = len(hints)
        
        if num_hints == 0:
            raise ValueError(f'Word has no hints: {word["word"]}')
        
        # Find existing state or create new one
        state = db.user_word_state.find_one({
            'userId': user_oid,
            'language': language,
            'wordId': word_id
        })
        
        if state:
            remaining_indexes = state.get('remainingHintIndexes', [])
        else:
            # Initialize with all hint indexes
            remaining_indexes = list(range(num_hints))
        
        # If no remaining hints, reset the list
        if not remaining_indexes:
            remaining_indexes = list(range(num_hints))
        
        # Choose a random hint index
        chosen_index = cls._random.choice(remaining_indexes)
        remaining_indexes.remove(chosen_index)
        
        # Update or create the user_word_state
        now = datetime.now(timezone.utc)
        
        db.user_word_state.update_one(
            {
                'userId': user_oid,
                'language': language,
                'wordId': word_id
            },
            {
                '$set': {
                    'wordUsed': True,
                    'remainingHintIndexes': remaining_indexes,
                    'updatedAt': now
                },
                '$setOnInsert': {
                    'createdAt': now
                }
            },
            upsert=True
        )
        
        return word, chosen_index
    
    @classmethod
    def get_word_by_id(cls, word_id: str) -> dict:
        """
        Get a word document by ID.
        
        Args:
            word_id: Word's MongoDB ObjectId as string
            
        Returns:
            Word document or None
        """
        db = get_db()
        try:
            return db.words.find_one({'_id': ObjectId(word_id)})
        except Exception:
            return None
    
    @classmethod
    def get_word_count(cls, language: str) -> int:
        """
        Get the count of active words for a language.
        
        Args:
            language: Language code
            
        Returns:
            Number of active words
        """
        db = get_db()
        return db.words.count_documents({
            'language': language,
            'active': True
        })
