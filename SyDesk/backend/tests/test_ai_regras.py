from app.ai.ai_service import _mesclar_com_regras, _parse_json_ia, _regras_locais


def test_seguranca_sempre_alta():
    p, c, justificativa = _regras_locais("Vazamento de dados", "usuários expostos", "defeito", "Rede")
    assert p == "ALTA"
    assert c >= 0.9
    assert "segurança" in justificativa.lower()


def test_critico_e_alta_mas_nao_estoura_confianca():
    p, c, _ = _regras_locais(
        "Servidor fora do ar", "o setor inteiro sem internet", "defeito", "Rede")
    assert p == "ALTA"
    assert c <= 0.92


def test_defeito_sem_sinais_tem_prioridade_minima_media():
    p, _, _ = _regras_locais("Ajuste no relatório", "preciso de uma pequena mudança", "defeito", "Sistemas")
    assert p == "MEDIA"


def test_duvida_simples_e_baixa():
    p, _, _ = _regras_locais("Dúvida", "gostaria de entender o processo", "duvida", "Sistemas")
    assert p == "BAIXA"


def _regra(prioridade="MEDIA", confianca=0.6, nivel="N2"):
    return {"prioridade": prioridade, "confianca": confianca, "justificativa": "regra",
            "nivel": nivel, "confianca_nivel": 0.6, "justificativa_nivel": "piso"}


def _ia(prioridade="MEDIA", confianca=0.8, nivel="N2"):
    return {"prioridade": prioridade, "confianca": confianca, "justificativa": "ia",
            "nivel": nivel, "confianca_nivel": 0.9, "justificativa_nivel": "ia nivel"}


def test_regra_alta_nunca_e_rebaixada_pela_ia():
    resultado = _mesclar_com_regras(_regra("ALTA", 0.8), _ia("BAIXA", 0.9))
    assert resultado["prioridade"] == "ALTA"
    assert resultado["origem"] == "HIBRIDA"


def test_trava_alta_nunca_n1():
    resultado = _mesclar_com_regras(_regra("ALTA", 0.8, "N2"), _ia("ALTA", 0.9, "N1"))
    assert resultado["prioridade"] == "ALTA"
    assert resultado["nivel"] != "N1"


def test_regra_so_eleva_nivel():
    resultado = _mesclar_com_regras(_regra("MEDIA", 0.6, "N3"), _ia("MEDIA", 0.8, "N1"))
    assert resultado["nivel"] == "N3"


def test_sem_ia_usa_regras():
    resultado = _mesclar_com_regras(_regra(), None)
    assert resultado["origem"] == "REGRA"
    assert resultado["origem_nivel"] == "REGRA"


def test_parse_json_com_cerca_markdown():
    bruto = "```json\n{\"prioridade\": \"ALTA\", \"confianca\": 85, \"nivel\": \"N2\"}\n```"
    dados = _parse_json_ia(bruto)
    assert dados is not None
    assert dados["prioridade"] == "ALTA"
    assert dados["confianca"] == 0.85
    assert dados["nivel"] == "N2"


def test_parse_json_invalido_retorna_none():
    assert _parse_json_ia("não é json") is None
    assert _parse_json_ia("") is None
    assert _parse_json_ia(None) is None


def test_parse_json_nivel_invalido_vira_n2():
    dados = _parse_json_ia('{"prioridade": "MEDIA", "nivel": "N9"}')
    assert dados is not None
    assert dados["nivel"] == "N2"
