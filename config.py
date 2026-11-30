import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or os.urandom(32)
    # Supply DATABASE_URL in the environment; no credentials are stored in source.
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "mysql+pymysql://localhost/expense_tracker")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
