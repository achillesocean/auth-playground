from contextlib import asynccontextmanager
from fastapi import FastAPI

from core.database import engine, create_db_and_tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Creating tables...")
    create_db_and_tables()
    yield

# Create the FastAPI app instance with the lifespan context manager.
app = FastAPI(
    title="Auth Playground",
    description="Exploring OAuth flow",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Idea Tank API!"}
