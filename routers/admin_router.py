from datetime import date
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import case, func
from sqlalchemy.orm import Session

from auth import require_admin
from database import get_db
from models import GameSession, GameStatus, User
from schemas import DailyReportResponse, UserReportRow

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/report/daily", response_model=DailyReportResponse)
def daily_report(
    report_date: date,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    num_users = (
        db.query(func.count(func.distinct(GameSession.user_id)))
        .filter(GameSession.game_date == report_date)
        .scalar()
        or 0
    )
    correct_guesses = (
        db.query(func.count(GameSession.id))
        .filter(
            GameSession.game_date == report_date,
            GameSession.status == GameStatus.WON,
        )
        .scalar()
        or 0
    )
    return DailyReportResponse(
        report_date=report_date, num_users=num_users, correct_guesses=correct_guesses
    )


@router.get("/report/user/{user_id}", response_model=List[UserReportRow])
def user_report(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    rows = (
        db.query(
            GameSession.game_date.label("game_date"),
            func.count(GameSession.id).label("words_tried"),
            func.sum(case((GameSession.status == GameStatus.WON, 1), else_=0)).label(
                "correct_guesses"
            ),
        )
        .filter(GameSession.user_id == user_id)
        .group_by(GameSession.game_date)
        .order_by(GameSession.game_date.desc())
        .all()
    )

    return [
        UserReportRow(
            game_date=r.game_date,
            words_tried=r.words_tried,
            correct_guesses=r.correct_guesses or 0,
        )
        for r in rows
    ]


@router.get("/users", response_model=List[dict])
def list_users(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    """Convenience endpoint so the admin UI can list user ids/usernames."""
    users = db.query(User).order_by(User.username).all()
    return [{"id": u.id, "username": u.username, "role": u.role.value} for u in users]
