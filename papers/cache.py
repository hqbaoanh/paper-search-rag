import json
import os

import redis

from papers.answer import PROMPT_VERSION

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
client = redis.Redis.from_url(REDIS_URL, socket_timeout=1, socket_connect_timeout=1)


def make_key(query, version):
    question = query.strip().lower()

    text = f"ask:{PROMPT_VERSION}:{version}:{question}"
    return text


def get(key):
    try:
        value = client.get(key)
    except redis.RedisError:
        return None
    if value is None:
        return None
    return json.loads(value)


def put(key, value):
    try:
        client.set(key, json.dumps(value), ex=86400)
    except redis.RedisError as e:
        print("cache failed:", e)
