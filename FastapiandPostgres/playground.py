""""Python with interact with Postgres without any Fastapi endpoints """

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine,text, select
#STEP - 1 Get the URL from .env file
load_dotenv()
DATABASE_URL= os.getenv("DATABASE_URL")
print(DATABASE_URL)

#STEP - 2 Engine = the road to the DATABASE
engine = create_engine(DATABASE_URL)
with engine.connect() as conn:
    version = conn.execute(text("SELECT version()")).scalar()
    print(f"Connected to {version}")

#.all() -> every row
#.first() -> only the first row
#.scalar() -> only the first value of the first row