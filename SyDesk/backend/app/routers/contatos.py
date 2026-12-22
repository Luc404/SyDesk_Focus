from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Contato, User
from app.schemas.contato import ContatoCreate, ContatoResponse

router = APIRouter(prefix="/contatos", tags=["Contatos"])

@router.get("", response_model=list[ContatoResponse])
def listar_contatos(user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    contatos = (db.query(Contato).filter(Contato.user_id == user.id)
                  .order_by(Contato.data_criacao).all())
    return [ContatoResponse(
        id=c.id, contato_id=c.contato_id,
        nome=c.contato.nome if c.contato else "",
        email=c.contato.email if c.contato else "",
        apelido=c.apelido, data_criacao=c.data_criacao) for c in contatos]

@router.post("", response_model=ContatoResponse, status_code=201)
def criar_contato(dados: ContatoCreate, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    alvo = (db.query(User)
              .filter(func.lower(User.email) == dados.email.strip().lower()).first())
    if alvo is None:
        raise HTTPException(404, "Usuário não encontrado.")
    if alvo.id == user.id:
        raise HTTPException(400, "Você não pode adicionar a si mesmo como contato.")
    if db.query(Contato).filter_by(user_id=user.id, contato_id=alvo.id).first():
        raise HTTPException(409, "Usuário já está na sua lista de contatos.")
    contato = Contato(user_id=user.id, contato_id=alvo.id, apelido=dados.apelido)
    db.add(contato)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Usuário já está na sua lista de contatos.")
    db.refresh(contato)
    return ContatoResponse(
        id=contato.id, contato_id=alvo.id, nome=alvo.nome, email=alvo.email,
        apelido=contato.apelido, data_criacao=contato.data_criacao)

@router.delete("/{contato_id}", status_code=204)
def remover_contato(contato_id: int, user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    contato = db.query(Contato).filter_by(id=contato_id, user_id=user.id).first()
    if contato is None:
        raise HTTPException(404, "Contato não encontrado.")
    db.delete(contato)
    db.commit()
