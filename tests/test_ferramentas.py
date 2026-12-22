import pytest

from assistente.ferramentas import consultar_pedido, digito_verificador, validar_chave_nfe

BASE = "3126120000000000019155001000001234100000001"  # CNPJ de exemplo, documento fictício
CHAVE = BASE + str(digito_verificador(BASE))


def test_digito_verificador_confere_com_calculo_manual():
    # 43 zeros e um 1 no fim: soma = 1 * 2, resto 2, dígito 9.
    assert digito_verificador("0" * 42 + "1") == 9


def test_chave_valida_extrai_os_campos():
    resultado = validar_chave_nfe(CHAVE)
    assert resultado["valida"]
    assert (resultado["uf"], resultado["emissao"], resultado["modelo"]) == ("MG", "12/2026", "55")
    assert (resultado["serie"], resultado["numero"]) == (1, 1234)


@pytest.mark.parametrize(
    ("chave", "motivo"),
    [
        ("123", "44 dígitos"),
        (CHAVE[:-1] + str((int(CHAVE[-1]) + 1) % 10), "verificador"),
        ("99" + CHAVE[2:], "UF"),
    ],
)
def test_chave_invalida_explica_o_motivo(chave, motivo):
    resultado = validar_chave_nfe(chave)
    assert not resultado["valida"]
    assert motivo in resultado["motivo"]


def test_pedido_inexistente():
    assert consultar_pedido("1") == {"encontrado": False, "numero": "1"}
