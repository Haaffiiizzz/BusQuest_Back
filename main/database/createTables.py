# Database setup is separate from the file import used by the Bus routes screen.
from database import engine
from models import Base
import json

# Create missing tables for the models registered on Base. This step does not import transit rows.
Base.metadata.create_all(engine)

# Unfinished import step. execute() below still needs a SQL statement before this script can finish.
insertDataSql = ""
with engine.connect() as connection:
    connection.execute()