"""Shared single-use token claims across servers. Needs REDIS_URL and DOORMAN_KEY."""
import os, redis, core

def install(client=None):
    r = client or redis.Redis.from_url(os.environ["REDIS_URL"])
    def claim(sig):
        try: return bool(r.set("tok:" + sig, 1, nx=True, ex=300))
        except redis.RedisError: return False  # fail closed
    core.claim = claim
