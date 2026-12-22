from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import require_roles
from app.models import Servico, Subservico, User
from app.models.enums import UserRole
from app.schemas.servico import SubservicoCreate, SubservicoResponse, SubservicoUpdate

router = APIRouter(prefix="/subservicos", tags=["Subserviços"])

@router.get("", response_model=list[SubservicoResponse])
def listar_subservicos(servico_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(Subservico)
    if servico_id is not None:
        q = q.filter(Subservico.servico_id == servico_id)
    return q.order_by(Subservico.nome).all()

@router.get("/{subservico_id}", response_model=SubservicoResponse)
def obter_subservico(subservico_id: int, db: Session = Depends(get_db)):
    sub = db.get(Subservico, subservico_id)
    if sub is None:
        raise HTTPException(404, "Subserviço não encontrado.")
    return sub

@router.post("", response_model=SubservicoResponse, status_code=201)
def criar_subservico(dados: SubservicoCreate,
                     _: User = Depends(require_roles(UserRole.ADMIN)),
                     db: Session = Depends(get_db)):
    if db.get(Servico, dados.servico_id) is None:
        raise HTTPException(400, "Serviço inválido.")
    sub = Subservico(**dados.model_dump())
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub

@router.put("/{subservico_id}", response_model=SubservicoResponse)
def atualizar_subservico(subservico_id: int, dados: SubservicoUpdate,
                         _: User = Depends(require_roles(UserRole.ADMIN)),
                         db: Session = Depends(get_db)):
    sub = db.get(Subservico, subservico_id)
    if sub is None:
        raise HTTPException(404, "Subserviço não encontrado.")
    valores = dados.dados_para_update()
    if valores.get("servico_id") is not None and db.get(Servico, valores["servico_id"]) is None:
        raise HTTPException(400, "Serviço inválido.")
    for campo, valor in valores.items():
        setattr(sub, campo, valor)
    db.commit()
    db.refresh(sub)
    return sub

@router.delete("/{subservico_id}", status_code=204)
def excluir_subservico(subservico_id: int,
                       _: User = Depends(require_roles(UserRole.ADMIN)),
                       db: Session = Depends(get_db)):
    sub = db.get(Subservico, subservico_id)
    if sub is None:
        raise HTTPException(404, "Subserviço não encontrado.")
    db.delete(sub)
    db.commit()
