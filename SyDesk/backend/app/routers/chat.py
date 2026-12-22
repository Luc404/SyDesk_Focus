from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas.chat import MensagemChatCreate
from app.services import chat_service
from app.websocket_manager import chat_manager

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.get("/mensagens")
def listar_mensagens(limite: int = 50, user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    return chat_service.listar_mensagens_gerais(db, limite)

@router.post("/mensagens", status_code=201)
async def enviar_mensagem(dados: MensagemChatCreate,
                          user: User = Depends(get_current_user),
                          db: Session = Depends(get_db)):
    msg = chat_service.gravar_mensagem(db, user, dados.conteudo)
    await chat_manager.broadcast("geral", {"tipo": "mensagem", "dados": msg})
    return msg
