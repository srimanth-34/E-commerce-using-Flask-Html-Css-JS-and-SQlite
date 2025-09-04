import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://flask_user:password123@localhost:3306/flask_shop"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
