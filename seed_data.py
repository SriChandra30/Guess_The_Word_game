from sqlalchemy.orm import Session

from models import Word

SEED_WORDS=[
    "APPLE", "BRAVE", "CRANE", "DELTA", "EAGLE",
    "FROST", "GRAPE", "HOUSE", "IVORY", "JOLLY",
    "KNIFE", "LEMON", "MANGO", "NOBLE", "OCEAN",
    "PIANO", "QUEEN", "RIVER", "STONE", "TIGER",
]

def seed_words(db:Session)->None:
    if db.query(Word).count()>0:
        return
    for word in SEED_WORDS:
        db.add(Word(word=word))
    db.commit()