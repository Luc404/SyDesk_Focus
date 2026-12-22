import hmac
import secrets
from datetime import timedelta
from fastapi import HTTPException, Response
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.config import settings
from app.models import Convidado, PasswordResetToken, User
from app.models.enums import UserRole, UserStatus
from app.security import (criar_access_token, criar_refresh_token,
                          decodificar_token, hash_senha, verificar_senha)
from app.utils import utcnow

ERRO_CREDENCIAIS = "Não foi possível validar as credenciais"

# ── Cookies ──────────────────────────────────────────────────────
def definir_cookies(response: Response, access: str, refresh: str) -> None:
    comum = dict(httponly=True, secure=settings.AUTH_COOKIE_SECURE,
                 samesite=settings.SESSION_COOKIE_SAMESITE, path="/")
    response.set_cookie(settings.SESSION_COOKIE_NAME, access,
                        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60, **comum)
    response.set_cookie(settings.REFRESH_COOKIE_NAME, refresh,
                        max_age=settings.REFRESH_TOKEN_EXPIRE_MINUTES * 60, **comum)

def limpar_cookies(response: Response) -> None:
    response.delete_cookie(settings.SESSION_COOKIE_NAME, path="/")
    response.delete_cookie(settings.REFRESH_COOKIE_NAME, path="/")

def emitir_sessao(response: Response, user: User) -> tuple[str, str]:
    access = criar_access_token(user.id, user.sessao_version)
    refresh = criar_refresh_token(user.id, user.sessao_version)
    definir_cookies(response, access, refresh)
    return access, refresh

# ── Login / senha ───────────────────────────────────────────────
def autenticar(db: Session, email: str, senha: str) -> User | None:
    user = (db.query(User)
              .filter(func.lower(User.email) == email.strip().lower()).first())
    if user is None or not verificar_senha(senha, user.senha):
        return None
    return user

def validar_senha_nova(senha: str) -> None:
    if len(senha or "") < settings.SENHA_MINIMO_CARACTERES:
        raise HTTPException(
            422, f"A senha deve ter no mínimo {settings.SENHA_MINIMO_CARACTERES} caracteres.")

def registrar_usuario(db: Session, dados) -> User:
    email = dados.email.strip().lower()
    if db.query(User).filter(func.lower(User.email) == email).first():
        raise HTTPException(409, "Já existe um usuário com este e-mail.")
    validar_senha_nova(dados.senha)
    convite = (db.query(Convidado)
                 .filter(func.lower(Convidado.email) == email).first())
    novo = User(
        nome=dados.nome.strip(), email=email, senha=hash_senha(dados.senha),
        data_nascimento=dados.data_nascimento,
        role=convite.role if convite else UserRole.USUARIO,
        unidade_id=convite.unidade_id if convite else None,
        setor_id=convite.setor_id if convite else None,
        area_atuacao=convite.area_atuacao if convite else None,
    )
    db.add(novo)
    db.flush()                     # usuário criado na transação...
    if convite:
        db.delete(convite)         # ...só então o convite é consumido
    db.commit()
    db.refresh(novo)
    return novo

# ── Refresh / logout ───────────────────────────────────────────
def renovar_sessao(db: Session, refresh_token: str | None) -> User:
    payload = decodificar_token(refresh_token or "", "refresh")
    if not payload:
        raise HTTPException(401, ERRO_CREDENCIAIS)
    try:
        user = db.get(User, int(payload.get("sub", 0)))
    except (TypeError, ValueError):
        raise HTTPException(401, ERRO_CREDENCIAIS)
    if (user is None or user.status != UserStatus.ATIVO
            or payload.get("ver") != user.sessao_version):
        raise HTTPException(401, ERRO_CREDENCIAIS)
    return user

def revogar_sessoes(db: Session, user: User) -> None:
    user.sessao_version += 1
    db.commit()

# ── Master key ────────────────────────────────────────────────
def autenticar_master_key(db: Session, master_key: str) -> User:
    admin = (db.query(User)
               .filter(func.lower(User.email) == settings.ADMIN_EMAIL.lower()).first())
    if admin is None:
        raise HTTPException(400, "Conta administrador não encontrada.")
    if admin.status != UserStatus.ATIVO:
        raise HTTPException(403, "Usuário inativo. Procure o administrador.")
    # tempo constante; chave vazia ou errada → mesma mensagem
    if not hmac.compare_digest((master_key or "").encode(), (settings.MASTER_KEY or "").encode()):
        raise HTTPException(401, "Chave mestre inválida.")
    return admin

# ── Recuperação de senha ─────────────────────────────────────
def criar_token_reset(db: Session, email: str) -> str | None:
    user = (db.query(User)
              .filter(func.lower(User.email) == email.strip().lower()).first())
    if user is None:
        return None
    db.query(PasswordResetToken).filter(PasswordResetToken.user_id == user.id).delete()
    token = secrets.token_urlsafe(48)
    registro = PasswordResetToken(
        user_id=user.id, token=token,
        expira_em=utcnow() + timedelta(minutes=settings.PASSWORD_RESET_EXPIRE_MINUTES))
    db.add(registro)
    db.flush()           # token ainda NÃO commitado
    return token

def validar_token_reset(db: Session, token: str) -> tuple[bool, str]:
    registro = (db.query(PasswordResetToken)
                  .filter(PasswordResetToken.token == token).first())
    if registro is None:
        return False, "Link inválido ou já utilizado."
    if registro.expira_em < utcnow():
        return False, "Link expirado. Solicite a recuperação novamente."
    return True, "Link válido."

def redefinir_senha(db: Session, token: str, nova_senha: str) -> None:
    registro = (db.query(PasswordResetToken)
                  .filter(PasswordResetToken.token == token).first())
    if registro is None or registro.expira_em < utcnow():
        raise HTTPException(400, "Link inválido ou expirado. Solicite a recuperação novamente.")
    validar_senha_nova(nova_senha)
    user = db.get(User, registro.user_id)
    if user is None:
        raise HTTPException(400, "Link inválido ou expirado. Solicite a recuperação novamente.")
    user.senha = hash_senha(nova_senha)
    user.sessao_version += 1           # derruba sessões antigas
    db.delete(registro)               # token de uso único
    db.commit()
