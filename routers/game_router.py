from datetime import date,datetime
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from auth import get_current_user
from database import get_db
from game_logic import MAX_GUESSES,can_start_new_game,evaluate_guess
from models import GameSession,GameStatus,Guess,User,Word
from schemas import GameStateResponse,GuessResult,GuessSubmit

router=APIRouter(prefix="/game",tags=["game"])

def _to_state(session: GameSession) -> GameStateResponse:
    guesses = [
        GuessResult(guess_number=g.guess_number, guess_word=g.guess_word, feedback=g.feedback)
        for g in session.guesses
    ]
    return GameStateResponse(session_id=session.id, status=session.status.value, guesses=guesses)


def _get_owned_session(db: Session, session_id: int, user_id: int) -> GameSession:
    session = db.query(GameSession).filter(GameSession.id == session_id).first()
    if not session or session.user_id != user_id:
        raise HTTPException(status_code=404, detail="Game session not found")
    return session


@router.post("/start", response_model=GameStateResponse)
def start_game(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not can_start_new_game(db, current_user.id):
        raise HTTPException(status_code=400, detail="Daily limit of 3 games reached")

    word = db.query(Word).order_by(func.random()).first()
    if not word:
        raise HTTPException(status_code=500, detail="No words available in the database")

    session = GameSession(
        user_id=current_user.id,
        word_id=word.id,
        game_date=date.today(),
        status=GameStatus.IN_PROGRESS,
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    return _to_state(session)


@router.get("/{session_id}", response_model=GameStateResponse)
def get_game_state(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = _get_owned_session(db, session_id, current_user.id)
    return _to_state(session)


@router.post("/{session_id}/guess", response_model=GameStateResponse)
def submit_guess(
    session_id: int,
    payload: GuessSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = _get_owned_session(db, session_id, current_user.id)

    if session.status != GameStatus.IN_PROGRESS:
        raise HTTPException(status_code=400, detail="This game has already ended")

    guess_count = len(session.guesses)
    if guess_count >= MAX_GUESSES:
        raise HTTPException(status_code=400, detail="No guesses remaining")

    answer = session.word.word
    feedback = evaluate_guess(payload.guess, answer)

    guess = Guess(
        session_id=session.id,
        guess_number=guess_count + 1,
        guess_word=payload.guess,
        feedback=feedback,
    )
    db.add(guess)

    if payload.guess == answer:
        session.status = GameStatus.WON
        session.completed_at = datetime.utcnow()
    elif guess_count + 1 >= MAX_GUESSES:
        session.status = GameStatus.LOST
        session.completed_at = datetime.utcnow()

    db.commit()
    db.refresh(session)

    return _to_state(session)
