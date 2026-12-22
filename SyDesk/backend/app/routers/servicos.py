from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import require_roles
from app.models import Servico, Setor, Ticket, User
from app.models.enums import UserRole
from app.schemas.servico import ServicoCreate, ServicoResponse, ServicoUpdate

router = APIRouter(prefix="/servicos", tags=["Serviços"])

def _serializar(servico: Servico) -> ServicoResponse:
    return ServicoResponse(
        id=servico.id, nome=servico.nome, descricao=servico.descricao,
        icone=servico.icone, setor_id=servico.setor_id,
        setor_nome=servico.setor.nome if servico.setor else None)

@router.get("", response_model=list[ServicoResponse])
def listar_servicos(db: Session = Depends(get_db)):
    return [_serializar(s) for s in db.query(Servico).order_by(Servico.nome).all()]

@router.get("/{servico_id}", response_model=ServicoResponse)
def obter_servico(servico_id: int, db: Session = Depends(get_db)):
    servico = db.get(Servico, servico_id)
    if servico is None:
        raise HTTPException(404, "Serviço não encontrado.")
    return _serializar(servico)

@router.post("", response_model=ServicoResponse, status_code=201)
def criar_servico(dados: ServicoCreate,
                  _: User = Depends(require_roles(UserRole.ADMIN)),
                  db: Session = Depends(get_db)):
    if dados.setor_id is not None and db.get(Setor, dados.setor_id) is None:
        raise HTTPException(400, "Setor inválido.")
    servico = Servico(**dados.model_dump())
    db.add(servico)
    db.commit()
    db.refresh(servico)
    return _serializar(servico)

@router.put("/{servico_id}", response_model=ServicoResponse)
def atualizar_servico(servico_id: int, dados: ServicoUpdate,
                      _: User = Depends(require_roles(UserRole.ADMIN)),
                      db: Session = Depends(get_db)):
    servico = db.get(Servico, servico_id)
    if servico is None:
        raise HTTPException(404, "Serviço não encontrado.")
    valores = dados.dados_para_update()
    if valores.get("setor_id") is not None and db.get(Setor, valores["setor_id"]) is None:
        raise HTTPException(400, "Setor inválido.")
    for campo, valor in valores.items():
        setattr(servico, campo, valor)
    db.commit()
    db.refresh(servico)
    return _serializar(servico)

@router.delete("/{servico_id}", status_code=204)
def excluir_servico(servico_id: int,
                    _: User = Depends(require_roles(UserRole.ADMIN)),
                    db: Session = Depends(get_db)):
    servico = db.get(Servico, servico_id)
    if servico is None:
        raise HTTPException(404, "Serviço não encontrado.")
    if db.query(Ticket).filter(Ticket.servico_id == servico_id).first():
        raise HTTPException(409, "Serviço possui chamados vinculados. Desative-o em vez de excluir.")
    try:
        db.delete(servico)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Serviço possui vínculos e não pode ser excluído.")
