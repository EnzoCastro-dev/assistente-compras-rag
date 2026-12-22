# Assistente de Compras com RAG

![testes](https://github.com/EnzoCastro-dev/assistente-compras-rag/actions/workflows/testes.yml/badge.svg)

Um assistente que responde dúvidas sobre políticas de compras, recebimento e notas fiscais **citando de onde tirou a resposta**. Ele também consulta pedidos e valida chaves de NF-e.

A empresa, os pedidos e os documentos são fictícios.

![Trechos encontrados pela busca](docs/busca.png)

## Como funciona

```mermaid
flowchart LR
    U[Pergunta] --> A[Agente]
    A <--> L[Claude]
    A --> B[Busca híbrida]
    A --> P[Consulta de pedido]
    A --> N[Validação de NF-e]
    B --> D[(Base de conhecimento)]
    A --> C[Conferência das citações]
    C --> R[Resposta com fontes]
    M[Clientes MCP] --> B & P & N
```

- **RAG:** os documentos são divididos por seção. A busca junta BM25 e TF-IDF de n-gramas com Reciprocal Rank Fusion.
- **Function calling:** o modelo escolhe entre três ferramentas e pode combinar várias na mesma resposta.
- **Citações conferidas:** o código compara cada fonte citada com o que a busca devolveu. Fonte inventada é separada em `citacoes_invalidas`.
- **MCP:** as mesmas ferramentas ficam disponíveis para qualquer cliente compatível.
- **Avaliação:** 18 perguntas com o trecho esperado medem a busca a cada push.

## Avaliação da busca

| Versão | Acerto na 1ª posição | Acerto nas 4 primeiras | MRR |
|---|---|---|---|
| Palavras inteiras | 77,8% | 88,9% | 0,824 |
| **Com corte no radical** | **88,9%** | **100%** | **0,935** |

A primeira versão não ligava "aprova" a "aprovação". O corte no radical resolveu. O conjunto é pequeno e serviu para fazer esse ajuste, então os números funcionam como trava de regressão, não como garantia para perguntas novas.

## Como rodar

Precisa de Python 3.12 ou mais novo.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn assistente.api:app
```

Abra `http://localhost:8000`. O botão **Só buscar trechos** funciona sem credencial. Para a resposta completa, configure o acesso à API da Anthropic, que é paga por uso:

```bash
ant auth login   # ou defina ANTHROPIC_API_KEY. CLI ant: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
```

| Comando | O que faz |
|---|---|
| `pytest` | Roda os testes, sem custo de API |
| `python avaliacao/avaliar.py` | Mede a qualidade da busca |
| `python -m assistente.servidor_mcp` | Inicia o servidor MCP por stdio |

## Decisões

- **Sem banco vetorial:** a base tem 20 trechos e cabe na memória. Um banco só traria mais infraestrutura.
- **TF-IDF em vez de embeddings:** roda sem baixar modelo e é fácil de explicar. A desvantagem é não reconhecer sinônimos distantes.
- **Testes com servidor simulado:** usam o SDK real, com respostas HTTP falsas. Cobrem o fluxo, não a qualidade do texto gerado.

## Próximos passos

- Comparar a busca atual com embeddings multilíngues
- Avaliar também a resposta final, não só a busca
- Adicionar login e limite de uso antes de publicar na internet
