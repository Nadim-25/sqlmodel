from dotenv import load_dotenv
load_dotenv()  # loads backend/.env automatically
import os
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import create_db_and_tables
import app.models.models
from app.routes import upload, user, process, delete, chat
from app.utils.token import verify_token, create_access_token

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
print(OPENAI_API_KEY)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    create_db_and_tables()
    print("Database initialized")

    yield

    # Shutdown (optional cleanup)
    print("App shutting down")


app = FastAPI(lifespan=lifespan)

@app.get("/")
def root():
    return {"message": "API is running"}

# token = create_access_token({"id": "ww"})
# print("created token", token)

# print("token",verify_token(token))


app.include_router(upload.router)
app.include_router(user.router)
app.include_router(process.router)
app.include_router(delete.router)
app.include_router(chat.router)