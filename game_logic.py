from datetime import date
from typing import List,Optional
from sqlalchemy.orm import Session
from models import GameSession

MAX_GUESSES=5
MAX_GAMES_PER_DAY=3

def evaluate_guess(guess:str,answer:str)->str:
    result=["X"]*5
    answer_letters: List[Optional[str]] = list(answer)

    for i in range(5):
        if guess[i]==answer[i]:
            result[i]="G"
            answer_letters[i]=None
    for i in range(5):
        if result[i]=="G":
            continue
        if guess[i] in answer_letters:
            result[i]="O"
            answer_letters[answer_letters.index(guess[i])]=None

    return "".join(result)

def games_played_today(db:Session,user_id:int,today:Optional[date]=None)->int:
    today=today or date.today()
    return (
        db.query(GameSession)
        .filter(GameSession.user_id==user_id,GameSession.game_date==today)
        .count()
    )

def can_start_new_game(db:Session,user_id:int)->bool:
    return games_played_today(db,user_id)<MAX_GAMES_PER_DAY