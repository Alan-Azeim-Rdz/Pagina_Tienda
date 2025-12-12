import os
from datetime import timedelta
from dotenv import load_dotenv
from urllib.parse import quote_plus

# Cargar variables de entorno
load_dotenv()

# SQL Server Connection string
_connection_string = r"Driver={ODBC Driver 17 for SQL Server};Server=LUX_ALAN\SQLEXPRESS;Database=STEAM_OG;Trusted_Connection=yes;"

class Config:
    """Configuración base para la aplicación Flask"""
    
    # SQL Server Connection using pyodbc with URL-encoded connection string
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URI",
        f"mssql+pyodbc:///?odbc_connect={quote_plus(_connection_string)}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = True  # Para debug
    
    # Session
    SESSION_TYPE = "filesystem"
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    
    # Security
    SECRET_KEY = os.getenv("SECRET_KEY", "tu_clave_secreta_muy_segura_2024")
    
    # Upload
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # Flask-Login
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
