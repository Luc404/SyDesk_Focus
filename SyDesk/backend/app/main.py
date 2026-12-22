from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

import app.models  # registra TODAS as tabelas no metadata
from app.config import settings
from app.database import Base, SessionLocal, engine, get_db
from app.seed import executar_seed
from app.routers import (ai, auth, chat, contatos, convidados, grupos, servicos,
                         setores, subservicos, tickets, unidades, users, ws)

def _colunas(db_engine, tabela: str) -> set[str]:
    insp = inspect(db_engine)
    if tabela not in insp.get_table_names():
        return set()
    return {c["name"] for c in insp.get_columns(tabela)}

def _add_coluna(conn, tabela: str, coluna: str, definicao: str):
    dialect = conn.dialect.name
    if dialect == "postgresql":
        conn.execute(text(f'ALTER TABLE {tabela} ADD COLUMN IF NOT EXISTS {coluna} {definicao}'))
    else:  # sqlite
        existentes = _colunas(conn.engine, tabela)
        if coluna not in existentes:
            conn.execute(text(f'ALTER TABLE {tabela} ADD COLUMN {coluna} {definicao}'))

def rodar_migracoes_leves(engine):
    with engine.begin() as conn:
        # Regra do projeto: toda coluna nova criada em um modelo exige também uma linha aqui.
        _add_coluna(conn, "users", "setor_id", "INTEGER REFERENCES setores(id)")
        _add_coluna(conn, "users", "area_atuacao", "VARCHAR(120)")
        _add_coluna(conn, "users", "sessao_version", "INTEGER DEFAULT 0")
        _add_coluna(conn, "convidados", "unidade_id", "INTEGER")
        _add_coluna(conn, "convidados", "setor_id", "INTEGER")
        _add_coluna(conn, "convidados", "area_atuacao", "VARCHAR(120)")
        _add_coluna(conn, "setores", "gerente_id", "INTEGER")
        _add_coluna(conn, "servicos", "setor_id", "INTEGER")
        _add_coluna(conn, "tickets", "subservico_id", "INTEGER")
        _add_coluna(conn, "tickets", "prioridade_ia", "BOOLEAN DEFAULT FALSE")
        _add_coluna(conn, "tickets", "prioridade_confianca", "FLOAT")
        _add_coluna(conn, "tickets", "prioridade_justificativa", "TEXT")
        _add_coluna(conn, "tickets", "prioridade_origem", "VARCHAR(20)")
        _add_coluna(conn, "tickets", "prioridade_classificada_em", "TIMESTAMP")
        _add_coluna(conn, "tickets", "nivel", "VARCHAR(2)")
        _add_coluna(conn, "tickets", "nivel_confianca", "FLOAT")
        _add_coluna(conn, "tickets", "nivel_justificativa", "TEXT")
        _add_coluna(conn, "tickets", "nivel_origem", "VARCHAR(20)")
        _add_coluna(conn, "tickets", "nivel_classificado_em", "TIMESTAMP")
        _add_coluna(conn, "tickets", "resposta_ia", "TEXT")
        _add_coluna(conn, "tickets", "resolvido_pela_ia", "BOOLEAN DEFAULT FALSE")
        _add_coluna(conn, "tickets", "resolucao_validada", "BOOLEAN")
        _add_coluna(conn, "tickets", "resolucao_validada_em", "TIMESTAMP")
        _add_coluna(conn, "tickets", "validada_por_id", "INTEGER")
        _add_coluna(conn, "tickets", "feedback_resolucao", "TEXT")
        _add_coluna(conn, "tickets", "requer_aprovacao_hardware", "BOOLEAN DEFAULT FALSE")
        _add_coluna(conn, "tickets", "aprovacao_hardware", "VARCHAR(20)")
        _add_coluna(conn, "tickets", "aprovacao_hardware_justificativa", "TEXT")
        _add_coluna(conn, "tickets", "aprovado_por_id", "INTEGER")
        _add_coluna(conn, "tickets", "aprovado_em", "TIMESTAMP")
        _add_coluna(conn, "tickets", "avaliacao_nota", "INTEGER")
        _add_coluna(conn, "tickets", "avaliacao_comentario", "TEXT")
        _add_coluna(conn, "tickets", "avaliacao_em", "TIMESTAMP")
        # índices únicos (idempotentes) + constraint lógica do gerente no PostgreSQL
        if conn.dialect.name == "postgresql":
            conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS uq_tecnico_servico "
                              "ON tecnico_servicos (user_id, servico_id)"))
            conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS uq_ticket_copia "
                              "ON ticket_copias (ticket_id, user_id)"))
            conn.execute(text("ALTER TABLE setores DROP CONSTRAINT IF EXISTS fk_setores_gerente"))
            conn.execute(text("ALTER TABLE setores ADD CONSTRAINT fk_setores_gerente "
                              "FOREIGN KEY (gerente_id) REFERENCES users(id) ON DELETE SET NULL"))
            conn.execute(text("ALTER TYPE user_role ADD VALUE IF NOT EXISTS 'ADMIN'"))
        # concluídos antigos sem validação voltam para EM_ANDAMENTO
        conn.execute(text(
            "UPDATE tickets SET status = 'EM_ANDAMENTO' "
            "WHERE status = 'CONCLUIDO' AND resolucao_validada IS NULL"))

@asynccontextmanager
async def lifespan(app: FastAPI):
    if not settings.SECRET_KEY:
        raise RuntimeError("SECRET_KEY é obrigatória.")
    Base.metadata.create_all(bind=engine)
    rodar_migracoes_leves(engine)
    db = SessionLocal()
    try:
        executar_seed(db)
    finally:
        db.close()
    yield

app = FastAPI(title="SyDesk API", version="1.0.0", lifespan=lifespan)

@app.get("/health", tags=["Saúde"])
def health(db: Session = Depends(get_db)):
    """Verificação simples de que a API e o banco respondem."""
    db.execute(text("SELECT 1"))
    return {"status": "ok"}

origens = settings.cors_origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=origens,
    allow_credentials="*" not in origens,       # credentials apenas sem "*"
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def master_key_middleware(request, call_next):
    if request.url.path == "/auth/master-key" and not settings.MASTER_KEY:
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=503,
                            content={"detail": "Login por chave mestre desativado."})
    return await call_next(request)

for router in (auth.router, users.router, tickets.router, servicos.router,
               subservicos.router, unidades.router, setores.router,
               convidados.router, ai.router, chat.router, grupos.router,
               contatos.router, ws.router):
    app.include_router(router)
