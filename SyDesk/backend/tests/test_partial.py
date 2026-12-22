import pytest
from pydantic import ValidationError

from app.schemas.partial import PartialUpdate


class Exemplo(PartialUpdate):
    nome: str | None = None
    unidade_id: int | None = None
    campos_limpaveis = {"unidade_id"}


def test_payload_vazio_e_rejeitado():
    with pytest.raises(ValidationError):
        Exemplo()


def test_string_vazia_sem_permissao_de_limpeza_e_rejeitada():
    with pytest.raises(ValidationError):
        Exemplo(nome="")


def test_string_com_espacos_e_preservada():
    assert Exemplo(nome="  Ana  ").dados_para_update() == {"nome": "  Ana  "}


def test_campo_limpavel_aceita_none_explicito():
    assert Exemplo(unidade_id=None).dados_para_update() == {"unidade_id": None}


def test_campos_nao_enviados_nao_entram_no_update():
    dados = Exemplo(nome="Ana").dados_para_update()
    assert dados == {"nome": "Ana"}
    assert "unidade_id" not in dados
