"""API HTTP e página de demonstração."""

import logging
from functools import lru_cache
from pathlib import Path

import anthropic
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import ferramentas
from .agente import Agente, RespostaIncompleta
from .busca import BuscaHibrida
from .documentos import carregar_base

log = logging.getLogger(__name__)
app = FastAPI(title="Assistente de Compras com RAG", version="1.0.0")


class Pergunta(BaseModel):
    pergunta: str = Field(min_length=3, max_length=1000)


class Chave(BaseModel):
    chave: str = Field(max_length=100)


@lru_cache
def obter_busca() -> BuscaHibrida:
    return BuscaHibrida(carregar_base())


def obter_agente() -> Agente:
    return Agente(obter_busca())


@app.get("/", include_in_schema=False)
def pagina() -> FileResponse:
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/saude")
def saude() -> dict:
    return {"status": "ok", "trechos": len(obter_busca().trechos)}


@app.post("/buscar")
def buscar(dados: Pergunta) -> list[dict]:
    """Só a etapa de recuperação. Funciona sem chave de API."""
    return [
        {
            "id": r.trecho.id,
            "documento": r.trecho.documento,
            "secao": r.trecho.secao,
            "texto": r.trecho.texto,
            "pontuacao": r.pontuacao,
        }
        for r in obter_busca().buscar(dados.pergunta)
    ]


@app.post("/validar-nfe")
def validar_nfe(dados: Chave) -> dict:
    return ferramentas.validar_chave_nfe(dados.chave)


@app.post("/perguntar")
def perguntar(dados: Pergunta, agente: Agente = Depends(obter_agente)) -> dict:
    """Resposta completa do agente. Precisa de credencial da API da Anthropic."""
    try:
        resposta = agente.perguntar(dados.pergunta)
    except RespostaIncompleta as erro:
        raise HTTPException(502, "O modelo não concluiu a resposta. Tente reformular.") from erro
    except anthropic.AuthenticationError as erro:
        raise HTTPException(503, "Credencial da API ausente ou inválida.") from erro
    except anthropic.RateLimitError as erro:
        raise HTTPException(429, "Limite de uso atingido. Tente em instantes.") from erro
    except anthropic.APIStatusError as erro:
        log.exception("Erro da API do modelo")
        raise HTTPException(502, "O serviço do modelo retornou um erro.") from erro
    except anthropic.APIConnectionError as erro:
        raise HTTPException(503, "Sem conexão com o serviço do modelo.") from erro
    except (anthropic.AnthropicError, TypeError) as erro:
        # O SDK acusa a falta de credencial antes de enviar a requisição.
        log.exception("Falha ao preparar a chamada ao modelo")
        raise HTTPException(503, "Modelo não configurado. Defina ANTHROPIC_API_KEY.") from erro
    return vars(resposta)
