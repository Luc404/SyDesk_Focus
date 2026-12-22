from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_senha(senha: str) -> str:
    return pwd_context.hash(senha)

def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        return pwd_context.verify(senha, senha_hash)
    except Exception:
        return False

def _criar_token(sub: str, versao: int, tipo: str, minutos: int) -> str:
    agora = datetime.now(timezone.utc)
    payload = {
        "sub": sub,              # id do usuário, sempre string
        "ver": versao,           # sessao_version no momento da emissão
        "tipo": tipo,            # "access" | "refresh"
        "exp": agora + timedelta(minutes=minutos),
        "iat": agora,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def criar_access_token(user_id: int, versao: int) -> str:
    return _criar_token(str(user_id), versao, "access", settings.ACCESS_TOKEN_EXPIRE_MINUTES)

def criar_refresh_token(user_id: int, versao: int) -> str:
    return _criar_token(str(user_id), versao, "refresh", settings.REFRESH_TOKEN_EXPIRE_MINUTES)

def decodificar_token(token: str, tipo_esperado: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None
    if payload.get("tipo") != tipo_esperado:
        return None
    return payload
