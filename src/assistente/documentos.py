"""Leitura da base de conhecimento e divisão em trechos."""

import re
from dataclasses import dataclass
from pathlib import Path

PASTA_PADRAO = Path(__file__).resolve().parents[2] / "base_conhecimento"


@dataclass(frozen=True)
class Trecho:
    """Uma seção de documento. O `id` é o que o modelo cita na resposta."""

    id: str
    documento: str
    secao: str
    texto: str

    @property
    def texto_para_busca(self) -> str:
        return f"{self.documento}. {self.secao}. {self.texto}"


def dividir_markdown(conteudo: str, prefixo: str) -> list[Trecho]:
    """Divide por seção (`##`), para cada trecho tratar de um só assunto."""
    titulo = re.search(r"^# (.+)$", conteudo, flags=re.M)
    documento = titulo.group(1).strip() if titulo else prefixo
    trechos = []
    for numero, bloco in enumerate(re.split(r"^## ", conteudo, flags=re.M)[1:], start=1):
        secao, _, texto = bloco.partition("\n")
        if texto.strip():
            trechos.append(Trecho(f"{prefixo}#{numero}", documento, secao.strip(), texto.strip()))
    return trechos


def carregar_base(pasta: Path = PASTA_PADRAO) -> list[Trecho]:
    trechos = []
    for arquivo in sorted(pasta.glob("*.md")):
        trechos += dividir_markdown(arquivo.read_text(encoding="utf-8"), arquivo.stem)
    if not trechos:
        raise ValueError(f"Nenhum documento encontrado em {pasta}")
    return trechos
