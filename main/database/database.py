from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

# These PostgreSQL settings belong to the database tools. The current map API reads files.
load_dotenv()

databasePassword = os.getenv("DATABASE_PASSWORD")

# The engine connects to the local BusQuest database when a tool requests a connection.
databaseUrl = f"postgresql+psycopg2://postgres:{databasePassword}@localhost/busquest"
engine = create_engine(databaseUrl)

# Create a session with Session() to work with the transit models in models.py.
Session = sessionmaker(autoflush=False, bind=engine)

def getDatabase():
    with Session() as session:
        yield session
