from fastapi import Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models import User
from app.models.enums import UserRole, UserStatus
from app.security import decodificar_token

ERRO_CREDENCIAIS = "Não foi possível validar as credenciais"

def _extrair_token(request: Request, authorization: str | None) -> str | None:
    token = request.cookies.get(settings.SESSION_COOKIE_NAME)
    if not token and authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
    return token

def get_current_user(
    request: Request,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    token = _extrair_token(request, authorization)
    if not token:
        raise HTTPException(status_code=401, detail=ERRO_CREDENCIAIS)
    payload = decodificar_token(token, "access")
    if not payload:
        raise HTTPException(status_code=401, detail=ERRO_CREDENCIAIS)
    try:
        user_id = int(payload.get("sub", ""))
    except (TypeError, ValueError):
        raise HTTPException(status_code=401, detail=ERRO_CREDENCIAIS)
    user = db.get(User, user_id)
    if (
        user is None
        or user.status != UserStatus.ATIVO
        or payload.get("ver") != user.sessao_version
    ):
        raise HTTPException(status_code=401, detail=ERRO_CREDENCIAIS)
    return user

def require_roles(*roles: UserRole):
    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Acesso negado para o seu perfil.")
        return user
    return _checker

def require_gestor_ou_role(*roles: UserRole):
    def _checker(user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)) -> User:
        if user.role in roles:
            return user
        from app.models import Setor
        eh_gestor = db.query(Setor).filter(Setor.gerente_id == user.id).first() is not None
        if not eh_gestor:
            raise HTTPException(status_code=403, detail="Acesso negado para o seu perfil.")
        return user
    return _checker
