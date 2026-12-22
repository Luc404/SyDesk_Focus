from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.models.enums import UserStatus
from app.schemas.auth import (ForgotPasswordRequest, LoginRequest, MasterKeyRequest,
                              RegisterRequest, ResetPasswordRequest, TokenResponse,
                              ValidarTokenResponse)
from app.schemas.common import MensagemResponse
from app.schemas.user import UserResponse
from app.services import auth_service, email_service, rate_limit_service

router = APIRouter(prefix="/auth", tags=["Autenticação"])

def _ip(request: Request) -> str:
    return request.client.host if request.client else "desconhecido"

def _limitar(chave: str, limite: int, janela: int) -> None:
    if not rate_limit_service.verificar_e_registrar(chave, limite, janela):
        raise HTTPException(429, "Muitas tentativas. Aguarde alguns minutos e tente novamente.")

@router.post("/register", response_model=UserResponse, status_code=201)
def register(dados: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    _limitar(f"register:{_ip(request)}", 5, 300)
    return auth_service.registrar_usuario(db, dados)

@router.post("/login", response_model=TokenResponse)
def login(dados: LoginRequest, request: Request, response: Response,
          db: Session = Depends(get_db)):
    _limitar(f"login:{_ip(request)}:{dados.email.lower()}", 10, 300)
    user = auth_service.autenticar(db, dados.email, dados.senha)
    if user is None:
        raise HTTPException(401, "E-mail ou senha inválidos.")
    if user.status != UserStatus.ATIVO:
        raise HTTPException(403, "Usuário inativo. Procure o administrador.")
    access, _ = auth_service.emitir_sessao(response, user)
    return TokenResponse(access_token=access, user=UserResponse.model_validate(user))

@router.post("/master-key", response_model=TokenResponse)
def login_master_key(dados: MasterKeyRequest, request: Request, response: Response,
                     db: Session = Depends(get_db)):
    _limitar(f"master:{_ip(request)}", 5, 300)
    admin = auth_service.autenticar_master_key(db, dados.master_key)
    access, _ = auth_service.emitir_sessao(response, admin)
    return TokenResponse(access_token=access, user=UserResponse.model_validate(admin))

@router.post("/refresh", response_model=TokenResponse)
def refresh(request: Request, response: Response, db: Session = Depends(get_db)):
    _limitar(f"refresh:{_ip(request)}", 30, 300)
    token = request.cookies.get(settings.REFRESH_COOKIE_NAME)
    user = auth_service.renovar_sessao(db, token)
    access, _ = auth_service.emitir_sessao(response, user)
    return TokenResponse(access_token=access, user=UserResponse.model_validate(user))

@router.post("/logout", response_model=MensagemResponse)
def logout(response: Response, db: Session = Depends(get_db),
           user: User = Depends(get_current_user)):
    auth_service.revogar_sessoes(db, user)      # incrementa sessao_version
    auth_service.limpar_cookies(response)
    return MensagemResponse(mensagem="Sessão encerrada.")

@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return user

@router.post("/forgot-password", response_model=MensagemResponse)
def forgot_password(dados: ForgotPasswordRequest, request: Request,
                    db: Session = Depends(get_db)):
    _limitar(f"forgot:{_ip(request)}:{dados.email.lower()}", 5, 900)
    # anti-enumeração: mesma resposta sempre
    resposta = MensagemResponse(mensagem=(
        "Se o e-mail estiver cadastrado, enviaremos as instruções de recuperação."))
    token = auth_service.criar_token_reset(db, dados.email)    # flush, sem commit
    if token is None:
        db.rollback()
        return resposta
    link = f"{settings.FRONTEND_URL}/redefinir-senha?token={token}"
    enviado = email_service.enviar_email(
        dados.email, "Recuperação de senha - SyDesk",
        f"Recebemos um pedido de recuperação de senha.\n\n"
        f"Acesse o link (válido por {settings.PASSWORD_RESET_EXPIRE_MINUTES} minutos):\n{link}\n\n"
        f"Se você não solicitou, ignore este e-mail.")
    if not enviado:
        db.rollback()            # SMTP falhou: token não fica ativo
        return resposta
    db.commit()
    return resposta

@router.get("/reset-password/validar", response_model=ValidarTokenResponse)
def validar_reset(token: str, db: Session = Depends(get_db)):
    valido, mensagem = auth_service.validar_token_reset(db, token)
    return ValidarTokenResponse(valido=valido, mensagem=mensagem)

@router.post("/reset-password", response_model=MensagemResponse)
def reset_password(dados: ResetPasswordRequest, db: Session = Depends(get_db)):
    auth_service.redefinir_senha(db, dados.token, dados.senha)
    return MensagemResponse(mensagem="Senha redefinida com sucesso. Faça login novamente.")
