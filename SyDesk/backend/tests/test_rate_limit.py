import uuid

from app.services.rate_limit_service import verificar_e_registrar


def test_permite_ate_o_limite_e_bloqueia_depois():
    chave = f"teste:{uuid.uuid4()}"
    assert verificar_e_registrar(chave, limite=2, janela_segundos=60) is True
    assert verificar_e_registrar(chave, limite=2, janela_segundos=60) is True
    assert verificar_e_registrar(chave, limite=2, janela_segundos=60) is False


def test_chaves_diferentes_sao_independentes():
    a, b = f"teste:{uuid.uuid4()}", f"teste:{uuid.uuid4()}"
    assert verificar_e_registrar(a, 1, 60) is True
    assert verificar_e_registrar(a, 1, 60) is False
    assert verificar_e_registrar(b, 1, 60) is True
