from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from database import Base,SessionLocal,engine
from seed_data import seed_words
from routers import admin_router,auth_router,game_router

Base.metadata.create_all(bind=engine)

app=FastAPI(title="Guess the Word Game API",version="1.0.0")

app.include_router(auth_router.router)
app.include_router(admin_router.router)
app.include_router(game_router.router)

@app.on_event("startup")
def on_startup()->None:
    db=SessionLocal()
    try:
        seed_words(db)
    finally:
        db.close()

app.mount("/",StaticFiles(directory="static",html=True),name="static")