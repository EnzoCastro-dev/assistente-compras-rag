"""Testa o agente com o SDK real e um servidor HTTP simulado (sem custo de API)."""

import json

import anthropic
import httpx2
import pytest

from assistente.agente import Agente, RespostaIncompleta, conferir_citacoes
from assistente.busca import BuscaHibrida
from assistente.documentos import carregar_base


def mensagem(conteudo, parada):
    return {
        "id": "msg_teste",
        "type": "message",
        "role": "assistant",
        "model": "claude-opus-5-6",
        "content": conteudo,
        "stop_reason": parada,
        "stop_sequence": None,
        "usage": {"input_tokens": 1, "output_tokens": 1},
    }


def criar_agente(respostas):
    recebidas, fila = [], iter(respostas)

    def responder(requisicao):
        recebidas.append(json.loads(requisicao.content))
        return httpx2.Response(200, json=next(fila))

    cliente = anthropic.Anthropic(api_key="teste", http_client=httpx2.Client(transport=httpx2.MockTransport(responder)))
    return Agente(BuscaHibrida(carregar_base()), cliente), recebidas


def chamar(nome, **entrada):
    bloco = {"type": "tool_use", "id": "toolu_1", "name": nome, "input": entrada}
    return mensagem([bloco], "tool_use")


def test_busca_responde_e_confere_as_fontes():
    texto = "A tolerância é de 2% [divergencias-de-nota-fiscal#1]. Inventado [politica-falsa#9]."
    agente, recebidas = criar_agente(
        [
            chamar("buscar_documentos", consulta="tolerância de preço"),
            mensagem([{"type": "text", "text": texto}], "end_turn"),
        ]
    )
    resposta = agente.perguntar("Qual a tolerância de preço?")

    assert resposta.fontes == ["divergencias-de-nota-fiscal#1"]
    assert resposta.citacoes_invalidas == ["politica-falsa#9"]
    assert resposta.ferramentas_usadas == ["buscar_documentos"]
    assert "até 2% acima do pedido" in json.dumps(recebidas[1]["messages"], ensure_ascii=False)


@pytest.mark.parametrize("parada", ["refusal", "max_tokens"])
def test_parada_inesperada_vira_erro(parada):
    agente, _ = criar_agente([mensagem([{"type": "text", "text": "parcial"}], parada)])
    with pytest.raises(RespostaIncompleta):
        agente.perguntar("Pergunta qualquer")


def test_citacao_repetida_conta_uma_vez():
    assert conferir_citacoes("[a#1] e [a#1]", {"a#1"}) == (["a#1"], [])
