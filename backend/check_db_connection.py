import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("Error: DATABASE_URL not found in .env")
    exit(1)

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        print("\nSuccess: Connected to database!")
        print(f"Database URL: {DATABASE_URL}")
except Exception as e:
    print(f"\nError: Failed to connect to database.\nDetails: {str(e)}")
    # Check if database exists error
    if "does not exist" in str(e):
        print("\nTip: The database specified in DATABASE_URL might not exist. You may need to create it manually using 'createdb' or pgAdmin.")
