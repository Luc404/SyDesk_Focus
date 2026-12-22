from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas.chat import GrupoCreate, GrupoMensagemCreate, ParticipanteAdd
from app.services import chat_service
from app.websocket_manager import chat_manager

router = APIRouter(prefix="/chat/grupos", tags=["Grupos de conversa"])

@router.get("")
def listar_grupos(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return chat_service.listar_grupos(db, user)

@router.post("", status_code=201)
def criar_grupo(dados: GrupoCreate, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    return chat_service.criar_grupo(db, user, dados.nome, dados.descricao)

@router.get("/{grupo_id}")
def obter_grupo(grupo_id: int, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    return chat_service.obter_grupo(db, user, grupo_id)

@router.post("/{grupo_id}/participantes")
def adicionar_participante(grupo_id: int, dados: ParticipanteAdd,
                           user: User = Depends(get_current_user),
                           db: Session = Depends(get_db)):
    return chat_service.adicionar_participante(db, user, grupo_id, dados.email)

@router.delete("/{grupo_id}/participantes/me", status_code=204)
def sair_do_grupo(grupo_id: int, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    chat_service.sair_do_grupo(db, user, grupo_id)

@router.get("/{grupo_id}/mensagens")
def listar_mensagens(grupo_id: int, user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    return chat_service.listar_mensagens_grupo(db, user, grupo_id)

@router.post("/{grupo_id}/mensagens", status_code=201)
async def enviar_mensagem(grupo_id: int, dados: GrupoMensagemCreate,
                          user: User = Depends(get_current_user),
                          db: Session = Depends(get_db)):
    msg = chat_service.gravar_mensagem(db, user, dados.conteudo, grupo_id=grupo_id)
    await chat_manager.broadcast(f"grupo:{grupo_id}", {"tipo": "mensagem", "dados": msg})
    return msg
