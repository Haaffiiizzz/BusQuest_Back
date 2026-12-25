from database import engine
from models import Base
import json

Base.metadata.create_all(engine)

insertDataSQL = ""
with engine.connect() as connection:
    connection.execute()