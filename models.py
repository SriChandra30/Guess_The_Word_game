import enum
from datetime import date,datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import relationship
from database import Base

class UserRole(str,enum.Enum):
    ADMIN="ADMIN"
    PLAYER="PLAYER"

class GameStatus(str,enum.Enum):
    IN_PROGRESS="IN_PROGRESS"
    WON="WON"
    LOST="LOST"

class User(Base):
    __tablename__="users"
    id=Column(Integer,primary_key=True,index=True)
    username=Column(String(50),unique=True,nullable=False,index=True)
    password_hash=Column(String(255),nullable=False)
    role=Column(Enum(UserRole),nullable=False,default=UserRole.PLAYER)
    created_at=Column(DateTime,default=datetime.utcnow)
    sessions=relationship("GameSession",back_populates="user")

class Word(Base):
    __tablename__="words"
    id=Column(Integer,primary_key=True,index=True)
    word=Column(String(5),unique=True,nullable=False)

class GameSession(Base):
    __tablename__="game_sessions"
    id=Column(Integer,primary_key=True,index=True)
    user_id=Column(Integer,ForeignKey("users.id"),nullable=False)
    word_id=Column(Integer,ForeignKey("words.id"),nullable=False)
    game_date=Column(Date,nullable=False,default=date.today)
    status=Column(Enum(GameStatus),nullable=False,default=GameStatus.IN_PROGRESS)
    created_at=Column(DateTime,default=datetime.utcnow)
    user=relationship("User",back_populates="sessions")
    word=relationship("Word")
    guesses=relationship(
        "Guess",back_populates="session",order_by="Guess.guess_number"
    )

class Guess(Base):
    __tablename__="guesses"
    __table_args__=(
        UniqueConstraint("session_id","guess_number",name="uq_session_guess_number"),
    )
    id=Column(Integer,primary_key=True,index=True)
    session_id=Column(Integer,ForeignKey("game_sessions.id"),nullable=False)
    guess_number=Column(Integer,nullable=False)
    guess_word=Column(String(5),nullable=False)
    feedback=Column(String(5),nullable=False)
    created_at=Column(DateTime,default=datetime.utcnow)
    session=relationship("GameSession",back_populates="guesses")