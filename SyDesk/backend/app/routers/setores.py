from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import require_roles
from app.models import Setor, User
from app.models.enums import UserRole
from app.schemas.servico import SetorCreate, SetorResponse, SetorUpdate

router = APIRouter(prefix="/setores", tags=["Setores"])

def _serializar(setor: Setor) -> SetorResponse:
    return SetorResponse(
        id=setor.id, nome=setor.nome, gerente_id=setor.gerente_id,
        gerente_nome=setor.gerente.nome if setor.gerente else None)

@router.get("", response_model=list[SetorResponse])
def listar_setores(db: Session = Depends(get_db)):
    return [_serializar(s) for s in db.query(Setor).order_by(Setor.nome).all()]

@router.get("/{setor_id}", response_model=SetorResponse)
def obter_setor(setor_id: int, db: Session = Depends(get_db)):
    setor = db.get(Setor, setor_id)
    if setor is None:
        raise HTTPException(404, "Setor não encontrado.")
    return _serializar(setor)

@router.post("", response_model=SetorResponse, status_code=201)
def criar_setor(dados: SetorCreate,
                _: User = Depends(require_roles(UserRole.ADMIN)),
                db: Session = Depends(get_db)):
    if dados.gerente_id is not None and db.get(User, dados.gerente_id) is None:
        raise HTTPException(400, "Gerente inválido.")
    setor = Setor(nome=dados.nome.strip(), gerente_id=dados.gerente_id)
    db.add(setor)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Já existe um registro com este nome.")
    db.refresh(setor)
    return _serializar(setor)

@router.put("/{setor_id}", response_model=SetorResponse)
def atualizar_setor(setor_id: int, dados: SetorUpdate,
                    _: User = Depends(require_roles(UserRole.ADMIN)),
                    db: Session = Depends(get_db)):
    setor = db.get(Setor, setor_id)
    if setor is None:
        raise HTTPException(404, "Setor não encontrado.")
    valores = dados.dados_para_update()
    if valores.get("gerente_id") is not None and db.get(User, valores["gerente_id"]) is None:
        raise HTTPException(400, "Gerente inválido.")
    for campo, valor in valores.items():
        setattr(setor, campo, valor)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Já existe um registro com este nome.")
    db.refresh(setor)
    return _serializar(setor)

@router.delete("/{setor_id}", status_code=204)
def excluir_setor(setor_id: int,
                  _: User = Depends(require_roles(UserRole.ADMIN)),
                  db: Session = Depends(get_db)):
    setor = db.get(Setor, setor_id)
    if setor is None:
        raise HTTPException(404, "Setor não encontrado.")
    db.delete(setor)
    db.commit()
