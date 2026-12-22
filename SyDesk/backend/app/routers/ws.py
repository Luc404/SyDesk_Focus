from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models import User
from app.models.enums import UserRole, UserStatus
from app.security import decodificar_token
from app.services import chat_service, ticket_service
from app.websocket_manager import chat_manager, ticket_manager

router = APIRouter(tags=["WebSockets"])

def _origem_permitida(websocket: WebSocket) -> bool:
    origem = websocket.headers.get("origin")
    if not origem:
        return True          # clientes não-navegador (testes, scripts)
    return origem in settings.ws_allowed_origins

def _autenticar_ws(db: Session, websocket: WebSocket, token_query: str | None) -> User | None:
    token = token_query or websocket.cookies.get(settings.SESSION_COOKIE_NAME)
    payload = decodificar_token(token or "", "access")
    if not payload:
        return None
    try:
        user = db.get(User, int(payload.get("sub", 0)))
    except (TypeError, ValueError):
        return None
    if (not user or user.status != UserStatus.ATIVO
            or payload.get("ver") != user.sessao_version):
        return None
    return user

@router.websocket("/ws/tickets")
async def ws_tickets(websocket: WebSocket, token: str | None = None,
                     db: Session = Depends(get_db)):
    if not _origem_permitida(websocket):
        await websocket.close(code=1008)
        return
    user = _autenticar_ws(db, websocket, token)
    if user is None or user.role != UserRole.ADMIN:
        await websocket.close(code=1008)
        return
    await ticket_manager.conectar(websocket)
    try:
        lista = ticket_service.listar_todos_detalhes(db)    # mesmo formato de /tickets/detalhes
        await websocket.send_json({"tipo": "tickets", "dados": lista})
        while True:
            await websocket.receive_text()    # keep-alive; ignora conteúdo
    except WebSocketDisconnect:
        pass
    finally:
        ticket_manager.desconectar(websocket)

@router.websocket("/ws/chat")
async def ws_chat(websocket: WebSocket, token: str | None = None,
                  grupo_id: int | None = None, db: Session = Depends(get_db)):
    if not _origem_permitida(websocket):
        await websocket.close(code=1008)
        return
    user = _autenticar_ws(db, websocket, token)
    if user is None:
        await websocket.close(code=1008)
        return
    sala = "geral"
    if grupo_id is not None:
        if not chat_service.eh_participante(db, grupo_id, user.id):
            await websocket.close(code=1008)   # valida ANTES de conectar
            return
        sala = f"grupo:{grupo_id}"
    await chat_manager.conectar(websocket, sala)
    try:
        while True:
            dados = await websocket.receive_json()
            conteudo = (dados.get("conteudo") or "").strip()[:2000]
            if not conteudo:
                continue
            if grupo_id is not None and not chat_service.eh_participante(db, grupo_id, user.id):
                await websocket.close(code=1008)
                return
            msg = chat_service.gravar_mensagem(db, user, conteudo, grupo_id=grupo_id)
            await chat_manager.broadcast(sala, {"tipo": "mensagem", "dados": msg})
    except WebSocketDisconnect:
        pass
    finally:
        chat_manager.desconectar(websocket, sala)
