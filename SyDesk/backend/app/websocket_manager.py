from fastapi import WebSocket

class ChatConnectionManager:
    def __init__(self):
        self.salas: dict[str, list[WebSocket]] = {}

    async def conectar(self, websocket: WebSocket, sala: str):
        await websocket.accept()
        self.salas.setdefault(sala, []).append(websocket)

    def desconectar(self, websocket: WebSocket, sala: str):
        conexoes = self.salas.get(sala, [])
        if websocket in conexoes:
            conexoes.remove(websocket)
        if not conexoes:
            self.salas.pop(sala, None)

    async def broadcast(self, sala: str, mensagem: dict):
        quebradas = []
        for ws in list(self.salas.get(sala, [])):
            try:
                await ws.send_json(mensagem)
            except Exception:
                quebradas.append(ws)      # não derruba as demais conexões
        for ws in quebradas:
            self.desconectar(ws, sala)

class TicketConnectionManager:
    def __init__(self):
        self.conexoes: list[WebSocket] = []

    async def conectar(self, websocket: WebSocket):
        await websocket.accept()
        self.conexoes.append(websocket)

    def desconectar(self, websocket: WebSocket):
        if websocket in self.conexoes:
            self.conexoes.remove(websocket)

    async def broadcast_lista(self, lista: list[dict]):
        quebradas = []
        for ws in list(self.conexoes):
            try:
                await ws.send_json({"tipo": "tickets", "dados": lista})
            except Exception:
                quebradas.append(ws)
        for ws in quebradas:
            self.desconectar(ws)

chat_manager = ChatConnectionManager()
ticket_manager = TicketConnectionManager()
