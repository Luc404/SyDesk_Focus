import uuid


def _criar_usuario(client, admin_headers, nome, email, role="USUARIO", servicos_ids=None):
    r = client.post("/users", headers=admin_headers, json={
        "nome": nome, "email": email, "senha": "senha123",
        "role": role, "servicos_ids": servicos_ids or [],
    })
    assert r.status_code == 201, r.text
    return r.json()


def _login(client, email, senha="senha123"):
    r = client.post("/auth/login", json={"email": email, "senha": senha})
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    client.cookies.clear()
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_master_key_desativada(client):
    r = client.post("/auth/master-key", json={"master_key": "qualquer"})
    assert r.status_code == 503


def test_me_retorna_admin(client, admin_headers):
    r = client.get("/auth/me", headers=admin_headers)
    assert r.status_code == 200
    assert r.json()["role"] == "ADMIN"
    assert "senha" not in r.json()


def test_sem_token_responde_401(client):
    r = client.get("/auth/me")
    assert r.status_code == 401
    assert r.json()["detail"] == "Não foi possível validar as credenciais"


def test_fluxo_completo_de_chamado(client, admin_headers, usuario_headers):
    sufixo = uuid.uuid4().hex[:8]

    unidade = client.post("/unidades", headers=admin_headers,
                          json={"nome": f"Unidade {sufixo}"})
    assert unidade.status_code == 201, unidade.text

    servico = client.post("/servicos", headers=admin_headers,
                          json={"nome": f"Rede {sufixo}"})
    assert servico.status_code == 201, servico.text
    servico_id = servico.json()["id"]

    tecnico = _criar_usuario(
        client, admin_headers, "Técnico Teste", f"tecnico-{sufixo}@teste.com",
        role="TECNICO", servicos_ids=[servico_id])
    assert tecnico["servicos_ids"] == [servico_id]
    tecnico_headers = _login(client, f"tecnico-{sufixo}@teste.com")

    # abertura: a IA/regras sempre classificam
    r = client.post("/tickets", headers=usuario_headers, json={
        "titulo": "Servidor fora do ar no setor inteiro",
        "descricao": "O servidor caiu e todos os computadores ficaram sem internet.",
        "servico_id": servico_id,
    })
    assert r.status_code == 201, r.text
    chamado = r.json()
    ticket_id = chamado["id"]
    assert chamado["prioridade"] == "ALTA"
    assert chamado["nivel"] != "N1"
    assert chamado["prioridade_origem"] in ("REGRA", "HIBRIDA", "IA")
    assert chamado["prioridade_justificativa"]
    assert chamado["tecnico_id"] == tecnico["id"]

    # subserviço inválido
    r = client.post("/tickets", headers=usuario_headers, json={
        "titulo": "Teste de subserviço", "descricao": "Descrição qualquer válida aqui",
        "servico_id": servico_id, "subservico_id": 99999})
    assert r.status_code == 400

    # visibilidade: outro usuário comum não acessa o chamado
    outro_email = f"outro-{sufixo}@teste.com"
    _criar_usuario(client, admin_headers, "Outro Usuário", outro_email)
    outro_headers = _login(client, outro_email)
    assert client.get(f"/tickets/{ticket_id}", headers=outro_headers).status_code == 403
    assert client.get("/tickets", headers=outro_headers).json() == []

    # listagem paginada com X-Total-Count
    r = client.get("/tickets/detalhes", headers=admin_headers)
    assert r.status_code == 200
    assert int(r.headers["X-Total-Count"]) >= 1
    assert r.json()[0]["cliente_nome"]

    # resumo
    r = client.get("/tickets/resumo", headers=admin_headers)
    assert r.status_code == 200
    assert set(r.json()) == {"total", "abertos", "em_andamento", "concluidos"}

    # cópias
    r = client.post(f"/tickets/{ticket_id}/copias", headers=usuario_headers,
                    json={"user_ids": [tecnico["id"]]})
    assert r.status_code == 201, r.text
    r = client.post(f"/tickets/{ticket_id}/copias", headers=usuario_headers,
                    json={"user_ids": [tecnico["id"]]})
    assert r.status_code == 409

    # mensagens
    r = client.post(f"/tickets/{ticket_id}/mensagens", headers=usuario_headers,
                    json={"conteudo": "Algum retorno?"})
    assert r.status_code == 201
    r = client.get(f"/tickets/{ticket_id}/mensagens", headers=usuario_headers)
    assert r.status_code == 200 and len(r.json()) >= 1

    # técnico conclui
    r = client.post(f"/tickets/{ticket_id}/concluir", headers=tecnico_headers)
    assert r.status_code == 200, r.text
    assert r.json()["status"] == "EM_ANDAMENTO"
    r = client.post(f"/tickets/{ticket_id}/concluir", headers=tecnico_headers)
    assert r.status_code == 400

    # devolver exige feedback
    r = client.post(f"/tickets/{ticket_id}/validar-resolucao",
                    headers=usuario_headers, json={"validado": False})
    assert r.status_code == 400

    # solicitante valida
    r = client.post(f"/tickets/{ticket_id}/validar-resolucao",
                    headers=usuario_headers, json={"validado": True})
    assert r.status_code == 200
    assert r.json()["status"] == "CONCLUIDO"

    # avaliação única
    r = client.post(f"/tickets/{ticket_id}/avaliar", headers=usuario_headers,
                    json={"nota": 5, "comentario": "Ótimo atendimento"})
    assert r.status_code == 200
    assert r.json()["avaliacao_nota"] == 5
    r = client.post(f"/tickets/{ticket_id}/avaliar", headers=usuario_headers,
                    json={"nota": 4})
    assert r.status_code == 409

    # métricas da equipe
    r = client.get("/users/equipe", headers=admin_headers)
    assert r.status_code == 200
    metrica = next(m for m in r.json() if m["tecnico_id"] == tecnico["id"])
    assert metrica["concluidos"] >= 1
    assert metrica["media_avaliacao"] == 5.0


def test_prioridade_nao_e_editavel(client, admin_headers, usuario_headers):
    sufixo = uuid.uuid4().hex[:8]
    servico = client.post("/servicos", headers=admin_headers,
                          json={"nome": f"Sistemas {sufixo}"}).json()
    r = client.post("/tickets", headers=usuario_headers, json={
        "titulo": "Dúvida sobre o sistema", "descricao": "Como faço para exportar?",
        "servico_id": servico["id"], "tipo_problema": "duvida"})
    ticket_id = r.json()["id"]
    antes = r.json()["prioridade"]
    r = client.put(f"/tickets/{ticket_id}", headers=admin_headers,
                   json={"prioridade": "ALTA", "titulo": "Dúvida atualizada"})
    assert r.status_code == 200
    assert r.json()["prioridade"] == antes
    assert r.json()["titulo"] == "Dúvida atualizada"


def test_refresh_por_cookie(client):
    r = client.post("/auth/login", json={"email": "admin@sydesk.com", "senha": "admin-teste-123"})
    assert r.status_code == 200
    client.cookies.delete("sydesk_access")
    r = client.post("/auth/refresh")
    assert r.status_code == 200
    assert r.json()["user"]["role"] == "ADMIN"
    client.cookies.clear()


def test_logout_revoga_token(client, usuario_headers):
    r = client.post("/auth/logout", headers=usuario_headers)
    assert r.status_code == 200
    r = client.get("/auth/me", headers=usuario_headers)
    assert r.status_code == 401
