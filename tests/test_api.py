import asyncio

import pytest
from fastapi.testclient import TestClient

from assistente.agente import Resposta, RespostaIncompleta
from assistente.api import app, obter_agente


@pytest.fixture
def cliente():
    yield TestClient(app)
    app.dependency_overrides.clear()


class AgenteFalso:
    def __init__(self, erro=None):
        self.erro = erro

    def perguntar(self, pergunta):
        if self.erro:
            raise self.erro
        return Resposta("ok", ["politica-de-compras#1"])


def test_busca_funciona_sem_chave(cliente):
    corpo = cliente.post("/buscar", json={"pergunta": "quantas cotações?"}).json()
    assert corpo[0]["id"] == "politica-de-compras#2"


def test_perguntar_devolve_fontes(cliente):
    app.dependency_overrides[obter_agente] = AgenteFalso
    assert cliente.post("/perguntar", json={"pergunta": "teste"}).json()["fontes"] == ["politica-de-compras#1"]


def test_resposta_incompleta_vira_502(cliente):
    app.dependency_overrides[obter_agente] = lambda: AgenteFalso(RespostaIncompleta("refusal"))
    assert cliente.post("/perguntar", json={"pergunta": "teste"}).status_code == 502


def test_pergunta_vazia_e_rejeitada(cliente):
    assert cliente.post("/buscar", json={"pergunta": ""}).status_code == 422


def test_servidor_mcp_expoe_as_ferramentas():
    from assistente.servidor_mcp import servidor

    nomes = {f.name for f in asyncio.run(servidor.list_tools())}
    assert nomes == {"buscar_documentos", "consultar_pedido", "validar_chave_nfe"}
