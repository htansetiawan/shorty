import os
import pymysql
from pymysql.cursors import DictCursor
from dotenv import load_dotenv
from contextlib import contextmanager

load_dotenv()

DATABASE_CONFIG = {
    'host': os.getenv('DATABASE_HOST', 'localhost'),
    'port': int(os.getenv('DATABASE_PORT', 3306)),
    'user': os.getenv('DATABASE_USER', 'root'),
    'password': os.getenv('DATABASE_PASSWORD', ''),
    'database': os.getenv('DATABASE_NAME', 'shorturl'),
    'charset': 'utf8mb4',
    'cursorclass': DictCursor
}

@contextmanager
def get_db_connection():
    connection = pymysql.connect(**DATABASE_CONFIG)
    try:
        yield connection
    finally:
        connection.close()

def init_database():
    config = DATABASE_CONFIG.copy()
    db_name = config.pop('database')
    
    connection = pymysql.connect(**config)
    try:
        with connection.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
            cursor.execute(f"USE {db_name}")
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS urls (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    short_code VARCHAR(20) UNIQUE NOT NULL,
                    original_url TEXT NOT NULL,
                    clicks INT DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_short_code (short_code)
                )
            """)
            
            connection.commit()
            print(f"Database '{db_name}' and table 'urls' initialized successfully")
    finally:
        connection.close()

if __name__ == "__main__":
    init_database()