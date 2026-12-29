# SyDesk Focus - Guia de Docker Compose

## Resumo rápido

```bash
# Subir tudo (backend, frontend, PostgreSQL, Redis)
docker compose up -d --build

# Acessar
#   Frontend: http://localhost:4200
#   Backend API:  http://localhost:8000
#   Docs: http://localhost:8000/docs

# Ver logs
docker compose logs -f          # todos
docker compose logs -f backend  # somente backend
docker compose logs -f frontend # somente frontend

# Derrubar
docker compose down
```

## Variáveis de ambiente

O `compose.yaml` lê do `SyDesk/backend/.env`. As mais usadas:

| Variável | Padrão | O que faz |
|----------|--------|-----------|
| `POSTGRES_PASSWORD` | `sydesk` | Senha do banco (sync com `DATABASE_URL`) |
| `POSTGRES_USER` | `sydesk` | Usuário do PostgreSQL |
| `DATABASE_URL` | calculado a partir de `POSTGRES_USER/PASSWORD/POSTGRES_DB` | URL do SQLAlchemy |
| `REDIS_URL` | `redis://redis:6379/0` | Conexão do Redis (rate limit) |
| `CORS_ORIGINS` | `http://localhost:4200,http://127.0.0.1:4200` | Origens permitidas no frontend |

**Para mudar**: edite `SyDesk/backend/.env` e rode `docker compose up -d --build`.

## Rede interna

Serviços se comunicam pelo nome do serviço na rede `sydesk_default`:

- `backend:8000` — API FastAPI (proxy `/api` e `/ws` do frontend)
- `db:5432` — PostgreSQL
- `redis:6379` — Redis (rate limit, sessões)
- `frontend:4200` — Angular (servido pelo nginx do container)

**Não use `localhost` dentro dos containers** — use os nomes dos serviços.

## Hot-reload (desenvolvimento)

Volumes já estão mapeados no `compose.yaml`:

- `./SyDesk/backend:/app` — altere um `.py` e o uvicorn `--reload` reinicia sozinho
- `./SyDesk/frontend:/app` — altere um `.ts`/`.html` e o ng serve detecta

Se o hot-reload parar:

```bash
docker compose down && docker compose up --build --force-rm
```

## Solução de problemas (o que já funciona no nosso sistema)

| Problema | O que verificar |
|----------|----------------|
| `pg_isready: connection refused` | `docker compose ps` — espere alguns seg. ou `docker compose restart db` |
| Redis não conecta | `docker compose ps | grep redis` — force rebuild se necessário |
| CORS 403/erro de origin | Verifique `CORS_ORIGINS` no `.env` do backend e reinicie `docker compose up -d backend` |
| `/api` dá 404 no frontend | `docker compose exec frontend ping backend` deve responder. Veja `docker compose logs frontend` |
| Porta 8000/80 ocupada no host | `lsof -i :8000`; mude a `ports` no `compose.yaml` se precisar |

## Acessar o container para debug

```bash
# Shell no backend
docker compose exec backend sh

# Shell no frontend  
docker compose exec frontend sh

# Listar arquivos do backend
docker compose exec backend ls -la /app

# Ver last 50 linhas do log do backend
docker compose logs backend --tail=50
```

## Próximos passos (já validados)

1. `docker compose up -d --build` — sobe tudo
2. Acesse `http://localhost:4200` e faça login (credenciais do seed)
3. Crie um chamado → veja classificação IA
4. Teste sidebar toggle → tema claro/escuro
5. Teste fluxo: login → chamado → IA → validar → avaliar

## O que já está no sistema (não precisa reimplementar)

- Backend FastAPI com SQLAlchemy 2.0 + PostgreSQL
- Frontend Angular 20 + Bootstrap 5 + Bootstrap Icons
- JWT com claim `ver` para revogação de sessão
- 13 routers (auth, users, tickets, servicos, subservicos, unidades, setores, convidados, ai, chat, grupos, contatos, ws)
- ThemeService com persistência em `localStorage`
- Sidebar fixa com botão hambúrguer (`bi-list`) e estado salvo
- Cores por status: ABERTO=azul, EM_ANDAMENTO=âmbar, CONCLUIDO=verde, CANCELADO=vermelho
- 26 testes pytest passando (health, login/refresh/logout, fluxo completo, prioridade não editável, master-key desativada, etc.)
- ESLint/angulare-eslint configurado; `npm run lint` e `npm run build` passando