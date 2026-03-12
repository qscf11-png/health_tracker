from sqlmodel import SQLModel, create_engine, Session
import os

DATABASE_URL = "sqlite:///./health_tracker.db"

# connect_args={"check_same_thread": False} 是 SQLite 特有，允許多執行緒存取
engine = create_engine(DATABASE_URL, echo=True, connect_args={"check_same_thread": False})

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
