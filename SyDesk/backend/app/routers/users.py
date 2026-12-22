from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models import User
from app.models.enums import UserRole
from app.schemas.user import (EquipeMetrica, UserCreate, UserResponse,
                              UserUpdate)
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Usuários"])

@router.post("", response_model=UserResponse, status_code=201)
def criar_usuario(dados: UserCreate,
                  _: User = Depends(require_roles(UserRole.ADMIN)),
                  db: Session = Depends(get_db)):
    return user_service.criar_usuario(db, dados)

@router.get("", response_model=list[UserResponse])
def listar_usuarios(_: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    return user_service.listar_usuarios(db)

@router.get("/equipe", response_model=list[EquipeMetrica])
def metricas_equipe(_: User = Depends(require_roles(UserRole.ADMIN)),
                    db: Session = Depends(get_db)):
    return user_service.metricas_equipe(db)      # declarada ANTES de /{user_id}

@router.get("/{user_id}", response_model=UserResponse)
def obter_usuario(user_id: int, _: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    usuario = db.get(User, user_id)
    if usuario is None:
        raise HTTPException(404, "Usuário não encontrado.")
    return usuario

@router.put("/{user_id}", response_model=UserResponse)
def atualizar_usuario(user_id: int, dados: UserUpdate,
                      ator: User = Depends(get_current_user),
                      db: Session = Depends(get_db)):
    alvo = db.get(User, user_id)
    if alvo is None:
        raise HTTPException(404, "Usuário não encontrado.")
    return user_service.atualizar_usuario(db, ator, alvo, dados)

@router.delete("/{user_id}", status_code=204)
def excluir_usuario(user_id: int,
                    ator: User = Depends(require_roles(UserRole.ADMIN)),
                    db: Session = Depends(get_db)):
    alvo = db.get(User, user_id)
    if alvo is None:
        raise HTTPException(404, "Usuário não encontrado.")
    user_service.excluir_usuario(db, ator, alvo)
