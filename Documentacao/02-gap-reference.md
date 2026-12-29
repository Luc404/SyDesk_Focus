# SyDesk Focus - Referência do que ainda falta (Gap Analysis)

## Status Geral
- [x] Backend FastAPI + SQLite (dev) / PostgreSQL (prod)
- [x] Frontend Angular 20 + Bootstrap 5 + Bootstrap Icons
- [x] JWT com claim `ver` para revogação de sessão
- [x] 13 routers (auth, users, tickets, servicos, subservicos, unidades, setores, convidados, ai, chat, grupos, contatos, ws)
- [x] Security: `security.py`, `dependencies.py`, `require_roles`, `require_gestor_ou_role`
- [x] Services: auth_service, user_service, ticket_service, chat_service, rate_limit_service, email_service
- [x] IA service: classificação híbrida IA+regras, trava ALPHA≠N1, resolução N1
- [x] WebSocket Manager: ticket_manager e chat_manager com broadcast
- [x] Seed e main.py com lifespan (create_all + migrações leves + seed idempotente)
- [x] 13 routers configurados e conectados
- [x] Frontend: layout, auth guard, role guard, interceptor 401→refresh, serviços (tickets, usuários, catálogo, IA, chat, grupos, contatos, WS)
- [x] Tema claro/escuro via ThemeService com persistência em localStorage
- [x] Sidebar fixa via position:fixed; botão hambúrguer (bi-list); estado salvo em localStorage
- [x] Cores por status: ABERTO=azul, EM_ANDAMENTO=âmbar, CONCLUIDO=verde, CANCELADO=vermelho (apenas no nome/sele)
- [x] 26 testes pytest passando (health, login/refresh/logout, fluxo API completo, prioridade não editável, master-key desativada, etc.)
- [x] ESLint/angulare-eslint configurado; `npm run lint` e `npm run build` passando
- [x] Git repo criado em https://github.com/Luc404/SyDesk_Focus
- [x] Docker Compose yaml, Dockerfiles, nginx.conf criados
- [x] Botão "Voltar" adicionado em 19 páginas
- [x] Documentação resumida do Docker Compose focada no SyDesk

---

## O que ainda FALTA (priority order)

### 1. Backend: corrigir warnings deprecation em pytest
- **Passlib `crypt` deprecated** - verificar se ainda há uso de hashes sem o novo algoritmo ou se pode atualizar a dependência
- **jose `datetime.utcnow()` deprecated** (Python 3.12) - já foi substituído por `utcnow()` em `app/utils.py`, confirmar se algum resto permanece usando `datetime` direto
- **Teste**: `cd SyDesk/backend && .venv/bin/python -m pytest -q tests/` → 26 passed com 30 warnings; remover avisos desnecessários

### 2. Frontend: resolver 173 warnings/errors de ESLint/angulare-eslint
- **principalmente** `prefer-inject` e `label-has-associated-control`
- **Ação**: corrigir componentes que ainda usam construtor injection em vez de `inject()`, e associar labels corretamente aos inputs (já foi feito em grande parte, mas restam alguns)
- **Verificar**: `npm run lint` → ver listagem completa; aplicar fixes ou criar baseline se necessário
- **Build**: `npm run build` já passa, mas lint é bloqueador para código limpo

### 3. IntegraçãoBackend + Frontend (ambos subidos)
- Subir `uvicorn app.main:app --port 8000` + `ng serve` com proxy `/api` e `/ws` apontando para backend local
- Testar fluxo completo:
  1. Login
  2. Criação de chamado
  3. Classificação IA
  4. Sidebar toggle (abrir/fechar)
  5. Troca de tema (claro/escuro)
  6. Cores de status nos selos
- Verificar se WebSocket funciona com proxy no Docker Compose (atualmente usa `backend` como hostname na rede `sydesk_default`)

### 4. (Opcional) Adicionar mais cobertura de testes
- Testes de integração end-to-end (e2e) usando o que já está disponível (Cypress/Playwright ou o próprio pytest com browser se houver interesse)
- Testes de performance no rate limit service
- Testes de carga no WebSocket broadcast

### 5. (Opcional) Otimizações de produção
- Substituir `build:` por `image:` no `compose.yaml` com tags fixas
- Usar secrets via `.env` ou Docker secret managers para `POSTGRES_PASSWORD`, `SECRET_KEY`
- Desabilitar `--reload` no backend e usar Gunicorn com workers
- Adicionar nginx real na frente do frontend em produção (o container nginx atual serve bem para dev)

---

## Checklist rápido para "terminar" o projeto

| Item | Status | Próximo passo |
|------|--------|--------------|
| Backend `pytest` sem warnings | ❌ em andamento | `cd backend && .venv/bin/python -m pytest -q tests/` ; corrigir `passlib` e `jose` deprecation |
| Frontend `npm run lint` sem erros | ❌ em andamento | `npm run lint` ; corrigir `prefer-inject` e `label-has-associated-control` |
| `npm run build` passando | ✅ já passa | manutenção |
| Integração backend+frontend rodando | ❌ pendente | `docker compose up -d` ; testar fluxo completo |
| Testes e2E (se houver interesse) | ❌ não iniciado | decidir ferramenta e escopo |
| Produção Docker otimizada | ❌ não iniciado | substituir `build:` por `image:`, secrets |

---

## Como verificar cada item

### Backend warnings
```bash
cd /home/lucas/Documentos/Programação/Focus Projetos/SyDesk Focus/SyDesk/backend
.venv/bin/python -m pytest -q tests/ 2>&1 | grep -E "warn|DEPRECATED|deprecated"
```

### Frontend lint
```bash
cd /home/lucas/Documentos/Programação/Focus Projetos/SyDesk Focus/SyDesk/frontend
npm run lint 2>&1 | grep -E "error|warning" | wc -l  # conta quantos restam
npm run lint 2>&1 | grep -E "^src" | head -20       # ver quais arquivos ainda têm erro
```

### Integração (ambos)
```bash
# No terminal 1
cd SyDesk/backend && .venv/bin/python -m uvicorn app.main:app --port 8000 &
# No terminal 2
cd SyDesk/frontend && npx ng serve --open  # ou docker compose up -d frontend + ng serve --proxy-config

# Testar:
# http://localhost:4200  (frontend)
# http://localhost:8000/docs  (backend API)
```

---

## Referências rápidas

- **Backend tests**: `SyDesk/backend/tests/` + `conftest.py`
- **Frontend ESLint config**: `SyDesk/frontend/eslint.config.js`
- **Docker Compose**: `compose.yaml` + `SyDesk/backend/Dockerfile` + `SyDesk/frontend/Dockerfile`
- **ThemeService**: `SyDesk/frontend/src/app/core/services/theme.service.ts`
- **Status colors**: `SyDesk/frontend/src/styles.css` + `SyDesk/frontend/src/app/core/utils/status.util.ts`
- **Botão Voltar**: `SyDesk/frontend/src/app/shared/botao-voltar.component.ts`

---

*Este arquivo deve ser lido em conjunto com `Documentacao/01-docker-compose.md` (guia de execução) e o código-fonte dos respectivos módulos.*