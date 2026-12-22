"""Mede a recuperação: o trecho certo aparece? Em que posição?"""

import json
from pathlib import Path

from assistente.busca import BuscaHibrida
from assistente.documentos import carregar_base

PERGUNTAS = Path(__file__).with_name("perguntas.json")


def avaliar(limite: int = 4) -> dict:
    busca = BuscaHibrida(carregar_base())
    casos = json.loads(PERGUNTAS.read_text(encoding="utf-8"))
    primeiro, encontrados, inverso, falhas = 0, 0, 0.0, []
    for caso in casos:
        ids = [r.trecho.id for r in busca.buscar(caso["pergunta"], limite)]
        if caso["esperado"] not in ids:
            falhas.append({**caso, "recebido": ids})
            continue
        posicao = ids.index(caso["esperado"]) + 1
        encontrados += 1
        primeiro += posicao == 1
        inverso += 1 / posicao
    n = len(casos)
    return {
        "perguntas": n,
        "acerto@1": round(primeiro / n, 3),
        f"acerto@{limite}": round(encontrados / n, 3),
        "mrr": round(inverso / n, 3),
        "falhas": falhas,
    }


if __name__ == "__main__":
    print(json.dumps(avaliar(), ensure_ascii=False, indent=2))
