import os
import redis
import json
from dotenv import load_dotenv

load_dotenv()

class CacheManager:
    def __init__(self):
        self.host = os.getenv('REDIS_HOST', 'localhost')
        self.port = int(os.getenv('REDIS_PORT', 6379))
        self.db = int(os.getenv('REDIS_DB', 0))
        self.password = os.getenv('REDIS_PASSWORD', None)
        self.client = None
        self._connect()
    
    def _connect(self):
        try:
            self.client = redis.Redis(
                host=self.host,
                port=self.port,
                db=self.db,
                password=self.password,
                decode_responses=True,
                socket_connect_timeout=1,
                socket_timeout=1
            )
            self.client.ping()
        except Exception as e:
            print(f"Warning: Could not connect to Redis at {self.host}:{self.port}")
            print(f"Cache operations will be skipped. Error: {e}")
            self.client = None
    
    def get(self, key):
        if not self.client:
            return None
        try:
            return self.client.get(key)
        except Exception as e:
            print(f"Cache get error: {e}")
            return None
    
    def set(self, key, value, expire=3600):
        if not self.client:
            return False
        try:
            return self.client.set(key, value, ex=expire)
        except Exception as e:
            print(f"Cache set error: {e}")
            return False
    
    def delete(self, key):
        if not self.client:
            return False
        try:
            return self.client.delete(key)
        except Exception as e:
            print(f"Cache delete error: {e}")
            return False
    
    def close(self):
        if self.client:
            self.client.close()

cache_manager = CacheManager()