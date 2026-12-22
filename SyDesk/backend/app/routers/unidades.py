from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import require_roles
from app.models import Unidade, User
from app.models.enums import UserRole
from app.schemas.servico import UnidadeCreate, UnidadeResponse, UnidadeUpdate

router = APIRouter(prefix="/unidades", tags=["Unidades"])

@router.get("", response_model=list[UnidadeResponse])
def listar_unidades(db: Session = Depends(get_db)):
    return db.query(Unidade).order_by(Unidade.nome).all()

@router.get("/{unidade_id}", response_model=UnidadeResponse)
def obter_unidade(unidade_id: int, db: Session = Depends(get_db)):
    unidade = db.get(Unidade, unidade_id)
    if unidade is None:
        raise HTTPException(404, "Unidade não encontrada.")
    return unidade

@router.post("", response_model=UnidadeResponse, status_code=201)
def criar_unidade(dados: UnidadeCreate,
                  _: User = Depends(require_roles(UserRole.ADMIN)),
                  db: Session = Depends(get_db)):
    unidade = Unidade(nome=dados.nome.strip())
    db.add(unidade)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Já existe um registro com este nome.")
    db.refresh(unidade)
    return unidade

@router.put("/{unidade_id}", response_model=UnidadeResponse)
def atualizar_unidade(unidade_id: int, dados: UnidadeUpdate,
                      _: User = Depends(require_roles(UserRole.ADMIN)),
                      db: Session = Depends(get_db)):
    unidade = db.get(Unidade, unidade_id)
    if unidade is None:
        raise HTTPException(404, "Unidade não encontrada.")
    for campo, valor in dados.dados_para_update().items():
        setattr(unidade, campo, valor)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Já existe um registro com este nome.")
    db.refresh(unidade)
    return unidade

@router.delete("/{unidade_id}", status_code=204)
def excluir_unidade(unidade_id: int,
                    _: User = Depends(require_roles(UserRole.ADMIN)),
                    db: Session = Depends(get_db)):
    unidade = db.get(Unidade, unidade_id)
    if unidade is None:
        raise HTTPException(404, "Unidade não encontrada.")
    db.delete(unidade)
    db.commit()
