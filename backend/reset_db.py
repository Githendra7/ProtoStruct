import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("Error: DATABASE_URL not found")
    exit(1)

engine = create_engine(DATABASE_URL)

with engine.connect() as connection:
    print("Dropping tables...")
    try:
        # Cascade ensures dependent tables (workflow_steps) are also dropped or constraints handled
        connection.execute(text("DROP TABLE IF EXISTS workflow_steps CASCADE;"))
        connection.execute(text("DROP TABLE IF EXISTS projects CASCADE;"))
        connection.commit()
        print("Success: Tables dropped. Restart the backend to recreate them with correct schema.")
    except Exception as e:
        print(f"Error dropping tables: {e}")
