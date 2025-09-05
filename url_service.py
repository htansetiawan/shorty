import hashlib
import time
from hashids import Hashids
from database import get_db_connection
from cache import cache_manager

class URLService:
    def __init__(self):
        self.hashids = Hashids(salt="shorturl_salt", min_length=6)
    
    def generate_short_code(self, url):
        timestamp = int(time.time() * 1000000)
        url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
        unique_id = int(url_hash, 16) + timestamp
        return self.hashids.encode(unique_id)
    
    def shorten_url(self, original_url):
        cache_key = f"url:{hashlib.md5(original_url.encode()).hexdigest()}"
        cached = cache_manager.get(cache_key)
        if cached:
            return cached, 'cache'
        
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT short_code FROM urls WHERE original_url = %s",
                    (original_url,)
                )
                existing = cursor.fetchone()
                
                if existing:
                    short_code = existing['short_code']
                    source = 'database'
                else:
                    short_code = self.generate_short_code(original_url)
                    max_retries = 5
                    for _ in range(max_retries):
                        try:
                            cursor.execute(
                                """INSERT INTO urls (short_code, original_url) 
                                   VALUES (%s, %s)""",
                                (short_code, original_url)
                            )
                            conn.commit()
                            break
                        except Exception as e:
                            if "Duplicate entry" in str(e):
                                short_code = self.generate_short_code(original_url + str(time.time()))
                            else:
                                raise e
                    source = 'new'
                
                cache_manager.set(cache_key, short_code, expire=3600)
                cache_manager.set(f"short:{short_code}", original_url, expire=3600)
                
                return short_code, source
    
    def get_original_url(self, short_code):
        cache_key = f"short:{short_code}"
        cached = cache_manager.get(cache_key)
        
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                if cached:
                    # Even if cached, still increment the click count
                    cursor.execute(
                        """UPDATE urls SET clicks = clicks + 1 
                           WHERE short_code = %s""",
                        (short_code,)
                    )
                    conn.commit()
                    return cached
                
                cursor.execute(
                    """SELECT original_url FROM urls 
                       WHERE short_code = %s""",
                    (short_code,)
                )
                result = cursor.fetchone()
                
                if result:
                    original_url = result['original_url']
                    cache_manager.set(cache_key, original_url, expire=3600)
                    
                    cursor.execute(
                        """UPDATE urls SET clicks = clicks + 1 
                           WHERE short_code = %s""",
                        (short_code,)
                    )
                    conn.commit()
                    
                    return original_url
                
                return None
    
    def get_stats(self, short_code):
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """SELECT * FROM urls WHERE short_code = %s""",
                    (short_code,)
                )
                return cursor.fetchone()