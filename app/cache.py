import json
import redis


# Redis client (if server not running, we handle errors gracefully)
redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True,
)


def get_cached_overall_gpa(user_id: int):
    key = f"gpa:{user_id}"
    try:
        data = redis_client.get(key)
    except redis.exceptions.ConnectionError:
        print(f"[CACHE] Redis not available when GET {key}")
        return None

    if not data:
        print(f"[CACHE] MISS for {key}")
        return None

    print(f"[CACHE] HIT for {key}")
    return json.loads(data)


def set_cached_overall_gpa(user_id: int, value: dict, expire_seconds: int = 60):
    key = f"gpa:{user_id}"
    try:
        redis_client.setex(key, expire_seconds, json.dumps(value))
        print(f"[CACHE] SET {key} (TTL={expire_seconds}s)")
    except redis.exceptions.ConnectionError:
        print(f"[CACHE] Redis not available when SET {key}")


def invalidate_cached_overall_gpa(user_id: int):
    key = f"gpa:{user_id}"
    try:
        redis_client.delete(key)
        print(f"[CACHE] INVALIDATE {key}")
    except redis.exceptions.ConnectionError:
        print(f"[CACHE] Redis not available when DELETE {key}")
