import os
import psycopg2
from psycopg2.extras import RealDictCursor
import json
import psycopg2.pool

class DatabaseManager:
    def __init__(self):
        self.host = os.getenv("POSTGRES_HOST", "postgres")
        self.database = os.getenv("POSTGRES_DB", "text_validation")
        self.user = os.getenv("POSTGRES_USER", "postgres")
        self.password = os.getenv("POSTGRES_PASSWORD", "postgres")
        self.port = os.getenv("POSTGRES_PORT", "5432")
        self.pool = psycopg2.pool.SimpleConnectionPool(
            1, 20,  # min, max connections
            host=self.host,
            database=self.database,
            user=self.user,
            password=self.password,
            port=self.port
        )
    
    def get_connection(self):
        return self.pool.getconn()
    
    def return_connection(self, conn):
        self.pool.putconn(conn)
    
    def save_text_result(self, text_hash: str, result_data: dict):
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO text_validation_results (sha256_hash, result_data)
                        VALUES (%s, %s)
                        ON CONFLICT (sha256_hash) 
                        DO UPDATE SET 
                            result_data = EXCLUDED.result_data,
                            updated_at = CURRENT_TIMESTAMP
                    """, (text_hash, json.dumps(result_data)))
                    conn.commit()
            return True
        except Exception as e:
            print(f"Database error: {e}")
            return False
    
    def get_recent_results(self, limit: int = 10):
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute("SELECT * FROM text_validation_results ORDER BY created_at DESC LIMIT %s", (limit,))
                    return cursor.fetchall()
        except Exception as e:
            print(f"Database error: {e}")
            return []

    def get_by_hash(self, hash):
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute("SELECT * FROM text_validation_results WHERE sha256_hash = %s", (hash,))
                    return cursor.fetchone()
        except Exception as e:
            print(f"Database error: {e}")
            return None


# Initialize database manager
db_manager = DatabaseManager()