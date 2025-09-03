from sqlmodel import Session, create_engine, SQLModel
from typing import Generator
from core.config import settings

engine = create_engine(settings.DATABASE_URL, echo=True, connect_args={"check_same_thread": False})

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


# in the game, this is synonymous to get_db(), right?
def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        
        yield session

