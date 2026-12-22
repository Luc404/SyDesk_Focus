from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import require_roles
from app.models import Convidado, Setor, Unidade, User
from app.models.enums import UserRole
from app.schemas.convidado import ConvidadoCreate, ConvidadoResponse, ConvidadoUpdate

router = APIRouter(prefix="/convidados", tags=["Convites"])

def _serializar(convite: Convidado) -> ConvidadoResponse:
    return ConvidadoResponse(
        id=convite.id, email=convite.email, role=convite.role,
        unidade_id=convite.unidade_id, setor_id=convite.setor_id,
        area_atuacao=convite.area_atuacao, data_criacao=convite.data_criacao,
        unidade_nome=convite.unidade.nome if convite.unidade else None,
        setor_nome=convite.setor.nome if convite.setor else None)

def _validar_vinculos(db: Session, unidade_id: int | None, setor_id: int | None) -> None:
    if unidade_id is not None and db.get(Unidade, unidade_id) is None:
        raise HTTPException(400, "Unidade inválida.")
    if setor_id is not None and db.get(Setor, setor_id) is None:
        raise HTTPException(400, "Setor inválido.")

def _validar_email_livre(db: Session, email: str, ignorar_id: int | None = None) -> None:
    email = email.strip().lower()
    q_convite = db.query(Convidado).filter(func.lower(Convidado.email) == email)
    if ignorar_id is not None:
        q_convite = q_convite.filter(Convidado.id != ignorar_id)
    if q_convite.first() or db.query(User).filter(func.lower(User.email) == email).first():
        raise HTTPException(409, "Este e-mail já foi convidado ou já está cadastrado.")

@router.get("", response_model=list[ConvidadoResponse])
def listar_convidados(_: User = Depends(require_roles(UserRole.ADMIN)),
                      db: Session = Depends(get_db)):
    return [_serializar(c) for c in db.query(Convidado).order_by(Convidado.email).all()]

@router.post("", response_model=ConvidadoResponse, status_code=201)
def criar_convidado(dados: ConvidadoCreate,
                    _: User = Depends(require_roles(UserRole.ADMIN)),
                    db: Session = Depends(get_db)):
    _validar_email_livre(db, dados.email)
    _validar_vinculos(db, dados.unidade_id, dados.setor_id)
    convite = Convidado(
        email=dados.email.strip().lower(), role=dados.role,
        unidade_id=dados.unidade_id, setor_id=dados.setor_id,
        area_atuacao=dados.area_atuacao)
    db.add(convite)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Este e-mail já foi convidado ou já está cadastrado.")
    db.refresh(convite)
    return _serializar(convite)

@router.put("/{convidado_id}", response_model=ConvidadoResponse)
def atualizar_convidado(convidado_id: int, dados: ConvidadoUpdate,
                        _: User = Depends(require_roles(UserRole.ADMIN)),
                        db: Session = Depends(get_db)):
    convite = db.get(Convidado, convidado_id)
    if convite is None:
        raise HTTPException(404, "Convite não encontrado.")
    valores = dados.dados_para_update()
    _validar_vinculos(db, valores.get("unidade_id"), valores.get("setor_id"))
    for campo, valor in valores.items():
        setattr(convite, campo, valor)
    db.commit()
    db.refresh(convite)
    return _serializar(convite)

@router.delete("/{convidado_id}", status_code=204)
def excluir_convidado(convidado_id: int,
                      _: User = Depends(require_roles(UserRole.ADMIN)),
                      db: Session = Depends(get_db)):
    convite = db.get(Convidado, convidado_id)
    if convite is None:
        raise HTTPException(404, "Convite não encontrado.")
    db.delete(convite)
    db.commit()
