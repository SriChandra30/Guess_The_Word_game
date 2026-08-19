# Guess The Word Game

A 5-letter word-guessing game developed as part of the OpenText internship project. The application implements the complete Guess the Word specification, featuring secure user authentication, role-based access, Wordle-style gameplay, database-backed game tracking, daily play restrictions, and administrative reporting. Built with **FastAPI + SQLAlchemy + SQLite**, with a plain HTML/CSS/JS frontend.

## Features
- Admin and User Roles
- User registration/login (JWT auth) with validated usernames and passwords
- 20 seeded 5-letter words, loaded automatically on first run
- Random server-side word selection
- Max 3 games per user per day, max 5 guesses per game
- Green / orange / grey letter feedback 
- Guess history persisted and redrawn in order
- Admin daily report (users played, correct guesses) and per-user report

## Game rules
- Each player gets a maximum of **3 new games per day**.
- Each game allows a maximum of **5 guesses**.
- Guess feedback per letter: **green** = correct letter & correct position,
  **orange** = correct letter but wrong position, **grey** = letter not in
  the word. Duplicate letters are handled correctly (a letter is only
  credited as many times as it actually appears in the answer).
- A correct guess ends the game as a win; using all 5 guesses without a
  match ends it as a loss.


## Validation rules
- **Username:** at least 5 letters, must include both an uppercase and a
  lowercase letter (letters only).
- **Password:** at least 5 characters, must include a letter, a digit, and
  one of `$ % * &`.



## Requirements:

fastapi==0.115.0
uvicorn==0.30.6
sqlalchemy==2.0.35
passlib==1.7.4
bcrypt==4.0.1
python-jose==3.3.0
pydantic==2.9.2
python-multipart==0.0.9

  
## To Run

```bash
uvicorn main:app --reload
```

Open **http://127.0.0.1:8000/** — the frontend, API, and docs
(**/docs**) are all served from the same app.


## Creating an admin user

Admins are just regular users promoted after registration:

1. Register the user through the UI like any player.
2. From a terminal in the project folder, run:
   ```bash
   python make_admin.py <username>
   ```
3. Log in as that user — the "Admin reports" section appears automatically
   for `ADMIN` role accounts and stays hidden for `PLAYER` accounts.


## Project layout

```
main.py            FastAPI app, mounts routers + static frontend
database.py         SQLAlchemy engine/session
models.py            ORM models: User, Word, GameSession, Guess
schemas.py            Pydantic request/response models + validators
auth.py                Password hashing, JWT, auth dependencies
game_logic.py            evaluate_guess(), daily-limit check
seed_data.py               Seeds the 20 starting words
make_admin.py                CLI helper to promote a user to ADMIN
routers/
  auth_router.py            /auth/register, /auth/login
  game_router.py              /game/start, /game/{id}, /game/{id}/guess
  admin_router.py               /admin/report/daily, /admin/report/user/{id}
static/                          Frontend (index.html, app.js, style.css)
```



