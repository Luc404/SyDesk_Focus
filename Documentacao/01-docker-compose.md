# SyDesk Focus - Guia de Docker Compose (Practical)

## Quick Start

```bash
# 1. Subir tudo pela primeira vez (build + up)
docker compose up -d --build

# 2. Acessar:
#   - Frontend: http://localhost:4200
#   - Backend API:  http://localhost:8000
#   - Docs (OpenAPI): http://localhost:8000/docs

# 3. Ver logs em tempo real:
docker compose logs -f    # todos os serviços
docker compose logs -f backend    # só o backend
docker compose logs -f frontend   # só o frontend

# 4. Derrubar tudo:
docker compose down

# 5. Reiniciar apenas um serviço:
docker compose restart backend
docker compose restart frontend
```

## Modificando variáveis de ambiente

O `compose.yaml` lê do arquivo `SyDesk/backend/.env`. Para mudar algo:

```bash
# 1. Edite o arquivo .env do backend
nano SyDesk/backend/.env

# 2. Rebuild e restart apenas o backend
docker compose build backend
docker compose up -d backend
```

Variáveis importantes e seus arquivos de origem:

| Variável | Arquivo | Padrão | O que muda |
|----------|---------|--------|-----------|
| `POSTGRES_PASSWORD` | `SyDesk/backend/.env` | `sydesk` | Senha do banco + usuário sync no DATABASE_URL |
| `POSTGRES_USER` | `SyDesk/backend/.env` | `sydesk` | Usuário do PostgreSQL |
| `DATABASE_URL` | `compose.yaml` (inline) | calculado a partir de POSTGRES_USER/PASSWORD/DB | Atualize manualmente se mudar user/password/db |
| `REDIS_URL` | `compose.yaml` (inline) | `redis://redis:6379/0` | Caso queira banco Redis diferente (0..N) |
| `CORS_ORIGINS` | `compose.yaml` (inline) | `http://localhost:4200,http://127.0.0.1:4200` | Adicione origens para permitir CORS no frontend |

## Adicionando um novo serviço (ex: Mailhog para teste de e-mail)

1. Adicione no final do `compose.yaml` (antes do `volumes:`):

```yaml
  mailhog:
    image: mailhog/mailhog:latest
    ports:
      - "8025:8025"   # interface web
    environment:
      - MH_SMTP_HOST=backend   # opcional, para o backend enviar e-mails reais
    depends_on:
      - backend
```

2. Rode:

```bash
docker compose up -d mailhog
```

3. Acesse: http://localhost:8025

4. No `auth_service.py`, verifique se `MAIL_URL` ou variáveis de SMTP usam `backend` como hostname (funciona pela rede docker).

---

## Hot-reload durante desenvolvimento

O `compose.yaml` monta volumes sincronizados:

```yaml
volumes:
  - ./SyDesk/backend:/app     # alterações .py são vistas ao recarregar
  - ./SyDesk/frontend:/app    # alterações .ts/.html são vistas pelo ng serve
```

### Backend (FastAPI)

- Rode `docker compose up -d backend` (ou `docker compose up -d` na primeira vez)
- O uvicorn já vem com `--reload` no command
- **Fluxo**: altere um arquivo `.py` dentro de `SyDesk/backend/` → salve → o container reinicia automaticamente

### Frontend (Angular)

- Rode `docker compose up -d frontend`
- O `ng serve` está dentro do container observando mudanças
- **Fluxo**: altere um `.ts` ou `.html` dentro de `SyDesk/frontend/src/` → salve → o navegador recarrega (se usar browser synchronizer) ou `docker compose exec frontend ng s -w` caso queira ver o webpack watch mode manual

**Dica**: Se o hot-reload parar de funcionar, rode:

```bash
docker compose down && docker compose up --build --force-rm
```

---

## Solução de problemas (troubleshooting)

### 1. "ERROR: for backend Cannot start service"

```bash
# Verificar o que ocupa a porta
lsof -i :8000   # ou netstat -tlnp | grep 8000 no Linux
# Ou na windows: netstat -ano | findstr :8000

# Se algo estiver na porta, pare-o ou mude a porta no compose.yaml
# Depois:
docker compose down
docker compose up -d --build
```

### 2. `pg_isready: connection refused`

```bash
# O postgres demora alguns segundos para ficar pronto após o up
# Verifique o status:
docker compose ps

# Se estiver "unhealthy", aguarde ou reinicie:
docker compose restart db
```

### 3. `redis.exceptions.ConnectionError`

```bash
# Verifique se o redis subiu:
docker compose ps | grep redis

# Se não estiver, force rebuild:
docker compose up -d --build redis
```

### 4. Erro de CORS

```bash
# Edite o .env do backend ou o compose.yaml
CORS_ORIGINS=http://localhost:4200,http://127.0.0.1:4200,http://192.168.1.50:4200

# Depois reinicie o backend
docker compose up -d backend
```

### 5. O frontend não conecta no backend (/api dá 404 ou CORS)

```bash
# Verifique se o nginx está rodando dentro do container frontend
docker compose exec frontend cat /etc/nginx/conf.d/default.conf

# Verifique se o backend está acessível da rede docker
docker compose exec frontend ping backend   # deve responder

# Verifique os logs
docker compose logs frontend
```

### 6. Quer entrar no container para debug?

```bash
# Shell no backend
docker compose exec backend sh   # ou /bin/sh /bin/bash dependendo da imagem

# Shell no frontend
docker compose exec frontend sh

# Ver filesystem do backend
docker compose exec backend ls -la /app

# Ver logs de apenas um serviço
docker compose logs backend --tail=50
```

### 7. Limpeza total (rebuild do zero)

```bash
docker compose down -v    # -v remove volumes (apaga dados do PostgreSQL!)
docker system prune -a    # remove imagens não usadas, parado containers, etc

# Depois suba do zero:
docker compose up -d --build
```

---

## Estrutura de arquivos

```
SyDesk/
├── backend/          # código Python FastAPI
│   ├── app/          # módulos do app
│   ├── Dockerfile    # imagem do backend
│   ├── .dockerignore # o que excluir da imagem
│   └── .env          # segredos (never commite!)
│
├── frontend/         # código Angular + nginx
│   ├── src/          # fontes componentes TS HTML
│   ├── Dockerfile    # build multi-stage (Node 22 → nginx)
│   ├── nginx.conf    # proxy /api e /ws -> backend
│   └── .dockerignore # ex: node_modules, dist, .angular
│
├── compose.yaml      # orquestração: services, networks, volumes
└── Documentacao/     # este guia e mais docs
```

---

## Próximos passos recomendados

1. **Suba o ambiente**: `docker compose up -d --build`
2. **Teste o fluxo básico**: acesse o frontend, faça login (credenciais do seed), crie um chamado, veja a classificação IA
3. **Teste o volume**: altere algo no backend (`app/utils.py`) e veja o hot-reload funcionar
4. **Ver o painel de e-mails** (caso adicione Mailhog): `http://localhost:8025`
5. **Quando estiver pronto para produção**: substitua `build:` por `image:` com tags específicas e ajuste secrets via Docker Swarm/K8s secret managers

---

## Histórico de mudanças neste guia

| Data | Mudança |
|------|---------|
| Criação | Guia inicial com visão geral, vars, rede, troubleshooting |
| Atualização | Adicionadas seções "Quick Start", "Hot-reload", "Adicionando serviços", "Shell no container", "Limpeza total" e exemplos de comandos mais práticos |
