# agent-eval-kit

Testa um agente de IA com casos de pergunta/resposta esperada, calcula a nota
(score) e gera um relatório de falhas. Sem chave de API: vem com um agente
local de exemplo (`MockAgent`, baseado em regras) e qualquer função
`agente(pergunta: str) -> str` pode ser plugada no lugar — inclusive uma que
chama um LLM de verdade, quando você tiver uma chave.

## Como rodar

Requer Python 3.10+ (só biblioteca padrão, sem dependências).

```bash
python3 run_eval.py                 # usa examples/cases.json
python3 run_eval.py meus-casos.json # seus próprios casos
python3 -m unittest discover -s tests -v
```

Saída de exemplo: `Score: 75% (3/4 passed, 1 failed)` seguida da lista de
falhas (id, pergunta, esperado, resposta) e do relatório em JSON. O processo
sai com código 1 se algum caso falhar — útil em CI.

## Exemplo de uso

```python
from agent_eval import Case, MockAgent, evaluate

cases = [Case("math", "What is 2 + 2?", "4", match="exact")]
report = evaluate(cases, MockAgent({"What is 2 + 2?": "4"}))
print(report.summary())   # Score: 100% (1/1 passed, 0 failed)
```

Modos de comparação (`match`): `contains` (padrão), `exact` e `regex`;
`case_sensitive` é opcional. Se o agente lançar exceção num caso, isso conta
como falha daquele caso, sem derrubar a avaliação inteira.

## O que eu aprendo com este projeto

Como transformar "parece que o agente responde bem" em número: casos de teste
versionados, nota reproduzível e relatório de falhas que mostra exatamente
onde o agente erra — a base de qualquer avaliação (eval) de agentes/LLMs.

## Limitações

Comparação é textual (contains/exact/regex), não semântica: uma resposta
correta com outras palavras pode falhar. O `MockAgent` é só um substituto
local; ele não chama nenhum modelo.
