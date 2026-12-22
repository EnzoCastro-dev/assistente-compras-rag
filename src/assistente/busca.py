"""Busca híbrida: BM25 (palavras) + TF-IDF de n-gramas (variações de escrita)."""

import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer

from .documentos import Trecho

PALAVRAS_VAZIAS = set(
    "a o as os um uma de do da dos das em no na nos nas e ou que qual quais como para por com "
    "se ser eu meu minha the quando quanto quantos quantas pode posso preciso tem ter ao aos".split()
)
TAMANHO_RADICAL = 5  # "aprova", "aprovado" e "aprovação" viram "aprov"
RRF_K = 60  # constante usual do Reciprocal Rank Fusion


@dataclass(frozen=True)
class Resultado:
    trecho: Trecho
    pontuacao: float


def normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in sem_acento if not unicodedata.combining(c))


def tokenizar(texto: str) -> list[str]:
    """Remove palavras vazias e corta no radical, para aproximar flexões do português."""
    palavras = re.findall(r"[a-z0-9]+", normalizar(texto))
    return [p if p.isdigit() else p[:TAMANHO_RADICAL] for p in palavras if p not in PALAVRAS_VAZIAS]


class BM25:
    def __init__(self, documentos: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.frequencias = [Counter(d) for d in documentos]
        self.tamanhos = [len(d) for d in documentos]
        self.tamanho_medio = sum(self.tamanhos) / len(documentos)
        presenca = Counter(termo for d in documentos for termo in set(d))
        n = len(documentos)
        self.idf = {t: math.log(1 + (n - q + 0.5) / (q + 0.5)) for t, q in presenca.items()}

    def pontuar(self, consulta: list[str]) -> list[float]:
        notas = []
        for freq, tamanho in zip(self.frequencias, self.tamanhos, strict=True):
            ajuste = self.k1 * (1 - self.b + self.b * tamanho / self.tamanho_medio)
            notas.append(sum(self.idf[t] * freq[t] * (self.k1 + 1) / (freq[t] + ajuste) for t in consulta if freq[t]))
        return notas


class BuscaHibrida:
    def __init__(self, trechos: list[Trecho]):
        self.trechos = trechos
        self.bm25 = BM25([tokenizar(t.texto_para_busca) for t in trechos])
        self.vetorizador = TfidfVectorizer(
            preprocessor=normalizar, analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True
        )
        self.matriz = self.vetorizador.fit_transform(t.texto_para_busca for t in trechos)

    def buscar(self, consulta: str, limite: int = 4) -> list[Resultado]:
        """Junta os dois rankings pela posição (RRF), sem comparar escalas diferentes."""
        termos = tokenizar(consulta)
        if not termos:
            return []
        vetor = self.vetorizador.transform([consulta])
        rankings = [self.bm25.pontuar(termos), (self.matriz @ vetor.T).toarray().ravel().tolist()]
        soma: Counter[int] = Counter()
        for notas in rankings:
            ordem = sorted((i for i, n in enumerate(notas) if n > 0), key=lambda i: -notas[i])
            for posicao, indice in enumerate(ordem, start=1):
                soma[indice] += 1 / (RRF_K + posicao)
        return [Resultado(self.trechos[i], round(n, 5)) for i, n in soma.most_common(limite)]
