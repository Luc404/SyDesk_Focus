from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.ai import ai_service
from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Ticket, User
from app.schemas.chat import ChatRequest, ChatResponse
from app.services import rate_limit_service, ticket_service

router = APIRouter(prefix="/ai", tags=["IA"])

@router.get("/status")
def status(user: User = Depends(get_current_user)):
    configurada = ai_service.ia_configurada()
    return {
        "ia_configurada": configurada,
        "chat_disponivel": True,           # chat sempre funciona (fallback por regras)
        "prioridade_automatica": True,     # classificação sempre funciona (regras)
        "provedor": settings.AI_BASE_URL,
        "modelo": settings.AI_MODEL_CHAT or settings.AI_MODEL_PRIORIDADE,
    }

@router.post("/chat", response_model=ChatResponse)
async def chat(dados: ChatRequest, user: User = Depends(get_current_user),
               db: Session = Depends(get_db)):
    if not rate_limit_service.verificar_e_registrar(
            f"ai_chat:{user.id}", settings.AI_CHAT_MAX_POR_HORA, 3600):
        raise HTTPException(429, "Limite de mensagens por hora atingido. Tente mais tarde.")
    contexto = None
    if dados.ticket_id:
        ticket = db.get(Ticket, dados.ticket_id)
        if ticket is None or not ticket_service.can_access(db, user, ticket):
            raise HTTPException(403, "Você não tem acesso a este chamado.")
        contexto = ticket_service.contexto_para_ia(db, ticket)
    resposta = await ai_service.responder_chat(
        db, user, dados.mensagem, dados.historico, contexto)
    return ChatResponse(resposta=resposta.resposta, modelo=resposta.modelo,
                        fontes=resposta.fontes, sugestoes=resposta.sugestoes)
