"""
Seed script for loading word packs into MongoDB.

Usage:
    python seed_words.py [--uri MONGO_URI] [--drop]

Options:
    --uri       MongoDB connection URI (default: from MONGO_URI env var)
    --drop      Drop existing words before seeding
"""

import os
import sys
import json
import argparse
from pathlib import Path
from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def load_word_pack(file_path: Path) -> dict:
    """Load a word pack JSON file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def seed_words(mongo_uri: str, drop_existing: bool = False):
    """
    Seed words from JSON files into MongoDB.
    
    Args:
        mongo_uri: MongoDB connection URI
        drop_existing: Whether to drop existing words first
    """
    # Connect to MongoDB
    client = MongoClient(mongo_uri)
    db_name = mongo_uri.rsplit('/', 1)[-1].split('?')[0] or 'undercover'
    db = client[db_name]
    
    print(f"Connected to database: {db_name}")
    
    # Create indexes
    db.words.create_index([('language', 1), ('word', 1)], unique=True)
    print("Created indexes on words collection")
    
    if drop_existing:
        result = db.words.delete_many({})
        print(f"Dropped {result.deleted_count} existing words")
    
    # Find word pack files
    seed_dir = Path(__file__).parent
    word_files = list(seed_dir.glob('words_*.json'))
    
    if not word_files:
        print("No word pack files found (words_*.json)")
        return
    
    total_inserted = 0
    total_updated = 0
    
    for word_file in word_files:
        print(f"\nProcessing: {word_file.name}")
        
        pack = load_word_pack(word_file)
        language = pack['language']
        words = pack['words']
        
        for word_entry in words:
            word = word_entry['word']
            hints = word_entry['hints']
            
            # Upsert the word document
            result = db.words.update_one(
                {'language': language, 'word': word},
                {
                    '$set': {
                        'hints': hints,
                        'active': True
                    }
                },
                upsert=True
            )
            
            if result.upserted_id:
                total_inserted += 1
            elif result.modified_count > 0:
                total_updated += 1
        
        print(f"  Language: {language}")
        print(f"  Words processed: {len(words)}")
    
    print(f"\n{'='*40}")
    print(f"Total inserted: {total_inserted}")
    print(f"Total updated: {total_updated}")
    
    # Print summary
    for lang in ['en', 'he']:
        count = db.words.count_documents({'language': lang, 'active': True})
        print(f"{lang.upper()} words: {count}")
    
    client.close()
    print("\nSeeding complete!")


def main():
    parser = argparse.ArgumentParser(
        description='Seed word packs into MongoDB'
    )
    parser.add_argument(
        '--uri',
        default=os.getenv('MONGO_URI', 'mongodb://localhost:27017/undercover'),
        help='MongoDB connection URI'
    )
    parser.add_argument(
        '--drop',
        action='store_true',
        help='Drop existing words before seeding'
    )
    
    args = parser.parse_args()
    seed_words(args.uri, args.drop)


if __name__ == '__main__':
    main()
