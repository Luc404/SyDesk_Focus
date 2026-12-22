import time
from app.config import settings

_memoria: dict[str, list[float]] = {}
_redis = None

def _cliente_redis():
    global _redis
    if _redis is None and settings.REDIS_URL:
        import redis
        _redis = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis

def verificar_e_registrar(chave: str, limite: int, janela_segundos: int) -> bool:
    """True = permitido (registrou); False = excedeu o limite."""
    agora = time.time()
    redis = _cliente_redis()
    if redis is not None:
        try:
            chave_r = f"rl:{chave}"
            pipe = redis.pipeline()
            pipe.zremrangebyscore(chave_r, 0, agora - janela_segundos)
            pipe.zadd(chave_r, {f"{agora}": agora})
            pipe.zcard(chave_r)
            pipe.expire(chave_r, janela_segundos)
            _, _, total, _ = pipe.execute()
            return total <= limite
        except Exception:
            pass  # Redis fora do ar: cai para memória
    marcas = [t for t in _memoria.get(chave, []) if t > agora - janela_segundos]
    if len(marcas) >= limite:
        _memoria[chave] = marcas
        return False
    marcas.append(agora)
    _memoria[chave] = marcas
    return True
