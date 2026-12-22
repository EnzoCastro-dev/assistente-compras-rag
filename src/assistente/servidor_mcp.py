"""Servidor MCP: expõe as mesmas ferramentas para qualquer cliente compatível."""

from mcp.server.mcpserver import MCPServer

from . import ferramentas
from .busca import BuscaHibrida
from .documentos import carregar_base

servidor = MCPServer("assistente-compras")
_busca = BuscaHibrida(carregar_base())


@servidor.tool()
def buscar_documentos(consulta: str) -> list[dict]:
    """Busca trechos nas políticas e procedimentos internos de compras."""
    return [{"id": r.trecho.id, "secao": r.trecho.secao, "texto": r.trecho.texto} for r in _busca.buscar(consulta)]


@servidor.tool()
def consultar_pedido(numero: str) -> dict:
    """Consulta status, valor e saldo de um pedido de compra (dados fictícios)."""
    return ferramentas.consultar_pedido(numero)


@servidor.tool()
def validar_chave_nfe(chave: str) -> dict:
    """Valida o formato e o dígito verificador de uma chave de NF-e."""
    return ferramentas.validar_chave_nfe(chave)


if __name__ == "__main__":
    servidor.run()
