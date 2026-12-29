# SyDesk Focus - Guia de Docker Compose

## Visão geral

Este projeto utiliza **Docker Compose** para orquestrar todos os serviços do sistema:
- **Backend** (FastAPI + Python)
- **Frontend** (Angular + nginx)
- **Banco de dados** (PostgreSQL)
- **Cache** (Redis)

## Arquivos criados

| Arquivo | Descrição |
|---------|-----------|
| `compose.yaml` | Define todos os serviços, redes e volumes |
| `SyDesk/backend/Dockerfile` | Imagem do backend (Python 3.12 slim) |
| `SyDesk/frontend/Dockerfile` | Build multi-stage: Node 22 → nginx |
| `SyDesk/frontend/nginx.conf` | Proxy pass para `/api` e `/ws` ao backend |
| `SyDesk/backend/.dockerignore` | Exclui venv, caches, segredos |
| `SyDesk/frontend/.dockerignore` | Exclui node_modules, dist, .angular |

## Como rodar

```bash
# 1. Build e sobe todos os containers
docker compose up -d --build

# 2. Acesse:
#   - Frontend: http://localhost:4200
#   - Backend API:  http://localhost:8000
#   - Docs API:     http://localhost:8000/docs

# 3. Para ver os logs de todos os serviços:
docker compose logs -f

# 4. Para derrubar tudo:
docker compose down
```

## Variáveis de ambiente

O `compose.yaml` lê do arquivo `SyDesk/backend/.env` (ou das `environment` definidas inline). As mais importantes:

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `POSTGRES_PASSWORD` | `sydesk` | Senha do usuário `sydesk` no PostgreSQL |
| `DATABASE_URL` | `postgresql+psycopg2://sydesk:sydesk@db:5432/sydesk` | URL de conexão do SQLAlchemy |
| `REDIS_URL` | `redis://redis:6379/0` | URL do Redis para rate limit |
| `CORS_ORIGINS` | `http://localhost:4200,http://127.0.0.1:4200` | Origens permitidas no CORS |

## Desenvolvimento com hot-reload

O `compose.yaml` monta o código como volume:

```yaml
volumes:
  - ./SyDesk/backend:/app     # backend: alterações de código são refletidas ao recarregar
  - ./SyDesk/frontend:/app    # frontend: código fonte disponível dentro do container
```

Isso significa que, no backend, o `--reload` do uvicorn reinicia a aplicação automaticamente ao salvar alterações. No frontend, o `ng serve` dentro do container observa as mudanças.

## Redes e comunicação interna

Os serviços comunicam-se pelo nome do serviço na rede `sydesk_default`:

- **Backend** → `db:5432` (PostgreSQL)
- **Backend** → `redis:6379` (Redis)
- **Frontend** → `backend:8000` (`/api` e `/ws`)
- **Frontend** → `db` e `redis` (para migrations, cache, etc.)

Isso substitui a necessidade de `localhost` dentro dos containers, permitendo que o mesmo `compose.yaml` funcione tanto em desenvolvimento quanto em produção (apenas mudando as imagens/versões).

## Problemas conhecidos e solução de problemas

| Problema | Causa | Solução |
|----------|-------|---------|
| `ERROR: for backend Cannot start service` | Porta 8000/80 já usada no host | Use `docker compose down` para liberar ou mude as `ports` no compose |
| `pg_isready: connection refused` | PostgreSQL ainda está inicializando | Aguarde alguns segundos; o healthcheck garante que o serviço só é considerado "ready" quando o banco aceitar conexões |
| `redis.exceptions.ConnectionError` | Redis não disponível | Verifique se `docker compose up` terminou de subir todos os serviços |
| `npm ERRO` no container frontend | `node_modules` desatualizado | Rode `docker compose down && docker compose up --build --force-rm` |
| Erro de CORS ao chamar `/api/*` | Origem não lista em `CORS_ORIGINS` | Adicione a origem no `.env` do backend ou no `compose.yaml` |

## Produção

Para produção, recomenda-se:

1. Substituir `build:` por `image:` com tags específicas.
2. Definir `POSTGRES_PASSWORD` e outras secrets via `.env` ou secret managers (Docker Swarm/K8s).
3. Usar `nginx` real na frente em vez do container nginx do frontend.
4. Persistir volumes `dados_postgres` em um backend externo (EBS, NFS).
5. Desabilitar `--reload` e usar um servidor WGI (Gunicorn) no backend.

## Próximos passos

- Verificar se o `docker compose up` sobe tudo corretamente.
- Testar o fluxo: login → criar chamado → classificação IA → sidebar toggle → tema claro/escuro.
- Caso queira adicionir Mailhog para teste de e-mails, basta adicionar um serviço `mailhog/mailpit` no `compose.yaml`.
