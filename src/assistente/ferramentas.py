"""Regras de negócio usadas pelo agente, pela API e pelo servidor MCP."""

import re

UFS = {
    "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO",
    "21": "MA", "22": "PI", "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL",
    "28": "SE", "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP", "41": "PR",
    "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF",
}  # fmt: skip

# Dados fictícios. Em produção, viriam da API do ERP.
PEDIDOS = {
    "4500001001": {
        "fornecedor": "Metalúrgica Horizonte (fictícia)",
        "status": "Recebido parcialmente",
        "valor_total": 18400.00,
        "itens": [{"material": "Chapa de aço 2mm", "pedido": 100, "recebido": 60}],
    },
    "4500001002": {
        "fornecedor": "Papelaria Central (fictícia)",
        "status": "Aguardando aprovação",
        "valor_total": 1250.90,
        "itens": [{"material": "Papel A4", "pedido": 50, "recebido": 0}],
    },
}


def consultar_pedido(numero: str) -> dict:
    pedido = PEDIDOS.get(numero.strip())
    if pedido is None:
        return {"encontrado": False, "numero": numero}
    return {"encontrado": True, "numero": numero.strip(), **pedido}


def digito_verificador(base: str) -> int:
    """Módulo 11 da chave de acesso: pesos de 2 a 9, da direita para a esquerda."""
    soma = sum(int(d) * (2 + i % 8) for i, d in enumerate(reversed(base)))
    resto = soma % 11
    return 0 if resto < 2 else 11 - resto


def validar_chave_nfe(chave: str) -> dict:
    """Confere o formato e o dígito. Não consulta a SEFAZ."""
    limpa = re.sub(r"[\s.\-]", "", chave)
    if not re.fullmatch(r"[0-9]{44}", limpa):
        return {"valida": False, "motivo": "A chave deve ter 44 dígitos numéricos."}
    if limpa[:2] not in UFS:
        return {"valida": False, "motivo": "Código de UF inexistente."}
    if digito_verificador(limpa[:43]) != int(limpa[43]):
        return {"valida": False, "motivo": "Dígito verificador incorreto."}
    return {
        "valida": True,
        "uf": UFS[limpa[:2]],
        "emissao": f"{limpa[4:6]}/20{limpa[2:4]}",
        "modelo": limpa[20:22],
        "serie": int(limpa[22:25]),
        "numero": int(limpa[25:34]),
        "observacao": "Só o formato foi conferido; a situação na SEFAZ não foi consultada.",
    }
