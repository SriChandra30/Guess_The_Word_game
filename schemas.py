from datetime import date
from typing import List
from pydantic import BaseModel,field_validator

class UserRegister(BaseModel):
    username:str
    password:str

    @field_validator("username")
    @classmethod
    def validate_username(cls,v:str)->str:
        if len(v) < 5:
            raise ValueError("Username must be at least 5 characters long")
        if not v.isalpha():
            raise ValueError("Username must contain letters only")
        if not any(c.isupper() for c in v):
            raise ValueError("Username must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Username must contain at least one lowercase letter")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls,v:str)->str:
        allowed_special=set("$%*&")
        if len(v) < 5:
            raise ValueError("Password must be at least 5 characters long")
        if not any(c.isalpha() for c in v):
            raise ValueError("Password must contain at least one letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        if not any(c in allowed_special for c in v):
            raise ValueError("Password must contain one of $, %, *, &")
        return v   

class TokenResponse(BaseModel):
    access_token:str
    token_type:str="bearer"
    role:str
    username:str

class GuessSubmit(BaseModel):
    guess:str
    @field_validator("guess")
    @classmethod
    def validate_guess(cls,v:str)->str:
        v=v.upper()
        if len(v)!=5 or not v.isalpha():
            raise ValueError("Guess must be exactly 5 letters")
        return v

class GuessResult(BaseModel):
    guess_number:int
    guess_word:str
    feedback:str

class GameStateResponse(BaseModel):
    session_id:int
    status:str
    guesses:List[GuessResult]
    max_guesses:int =5

class DailyReportResponse(BaseModel):
    report_date:date
    num_users:int
    correct_guesses:int

class UserReportRow(BaseModel):
    game_date:date
    words_tried:int
    correct_guesses:int
