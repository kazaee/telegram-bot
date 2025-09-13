# app/create_tables.py
from app.db import Base, get_sync_engine

def create_tables():
    engine = get_sync_engine()
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully!")

if __name__ == "__main__":
    create_tables()
