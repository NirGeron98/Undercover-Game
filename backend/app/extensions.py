"""
Application extensions and database client management.
Provides MongoDB client singleton and database initialization.
"""

from pymongo import MongoClient
from pymongo.database import Database

# Global database reference
_db: Database = None
_client: MongoClient = None


def init_db(app):
    """
    Initialize MongoDB connection and create indexes.
    
    Args:
        app: Flask application instance
    """
    global _db, _client
    
    mongo_uri = app.config['MONGO_URI']
    _client = MongoClient(mongo_uri)
    
    # Extract database name from URI or use default
    db_name = mongo_uri.rsplit('/', 1)[-1].split('?')[0] or 'undercover'
    _db = _client[db_name]
    
    # Create indexes
    _create_indexes()
    
    app.logger.info(f"Connected to MongoDB database: {db_name}")


def _create_indexes():
    """Create required database indexes."""
    # Users collection - unique googleId for Google OAuth
    _db.users.create_index('googleId', unique=True)
    
    # Users collection - index on email for lookups
    _db.users.create_index('email')
    
    # Words collection - unique compound index on language and word
    _db.words.create_index(
        [('language', 1), ('word', 1)],
        unique=True
    )
    
    # User word state - unique compound index
    _db.user_word_state.create_index(
        [('userId', 1), ('language', 1), ('wordId', 1)],
        unique=True
    )
    
    # User word state - query optimization index
    _db.user_word_state.create_index(
        [('userId', 1), ('language', 1), ('wordUsed', 1)]
    )
    
    # Games collection - index on userId
    _db.games.create_index('userId')


def get_db() -> Database:
    """
    Get the database instance.
    
    Returns:
        MongoDB database instance
        
    Raises:
        RuntimeError: If database not initialized
    """
    if _db is None:
        raise RuntimeError("Database not initialized. Call init_db first.")
    return _db


def close_db():
    """Close the database connection."""
    global _client
    if _client:
        _client.close()
        _client = None
