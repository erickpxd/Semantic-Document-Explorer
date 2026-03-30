# Semantic Document Explorer

Projeto em Python para ingestao e exploracao de documentos com:

- leitura de PDF e TXT
- embeddings
- busca semantica
- classificacao
- deteccao de anomalias
- API minima para ingestao e busca

## Descricao geral

Este projeto implementa a base de um sistema inteligente para navegar em um corpus de documentos
usando embeddings, busca semantica e mecanismos de controle de qualidade. Ate a semana 4, o
repositorio cobre a ingestao inicial de documentos, o processamento de texto, a geracao de
embeddings, a busca semantica, a classificacao, a deteccao de anomalias e uma API minima.

## Declaracao de dominio

O dominio atual escolhido para o projeto e:

- `documentacao tecnica e materiais introdutorios de Ciencia de Dados, Machine Learning e Inteligencia Artificial`

Esse dominio foi escolhido porque:

- possui documentos abertos com facilidade
- e coerente com o escopo academico do capstone
- permite validar embeddings, busca semantica e controle de qualidade em um corpus textual tecnico

## Estrutura inicial

- `src/semantic_docs/`: codigo principal
- `data/raw/`: documentos originais
- `data/processed/`: arquivos gerados no processamento
- `scripts/`: exemplos de execucao
- `tests/`: testes

## Componentes do sistema

- `loaders`: leitura de arquivos PDF e TXT
- `processing`: limpeza e divisao de texto em partes menores
- `embeddings`: geracao de vetores com Sentence Transformers
- `retrieval`: busca semantica com similaridade de cosseno
- `ml`: classificacao e deteccao de anomalias
- `demo`: exemplos praticos de uso
- `api`: endpoints HTTP com FastAPI
- `services`: pipeline reutilizavel em memoria

Fluxo principal:

```text
documentos -> carregamento -> processamento -> embeddings -> analise -> resultados
```

## Configuracao do ambiente

1. Criar ambiente virtual:

```bash
python3 -m venv .venv
```

2. Ativar o ambiente:

```bash
source .venv/bin/activate
```

3. Instalar dependencias:

```bash
.venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -r requirements-embeddings.txt
.venv/bin/pip install -e .
```

Observacao:
`sentence-transformers` usa `torch`. Neste projeto, a instalacao de `torch` foi separada para forcar a versao de CPU e evitar downloads desnecessarios de CUDA.

## Exemplo de leitura de PDF

Coloque um arquivo PDF em `data/raw/` e execute:

```bash
.venv/bin/python scripts/read_pdf_example.py data/raw/seu_arquivo.pdf
```

## Exemplo de leitura e divisao em partes menores

Coloque arquivos PDF e TXT em `data/raw/` e execute:

```bash
.venv/bin/python scripts/read_and_chunk_example.py data/raw
```

## Exemplo de geracao de embeddings

Coloque arquivos PDF e TXT em `data/raw/` e execute:

```bash
.venv/bin/python scripts/generate_embeddings_example.py data/raw
```

Observacao:
na primeira execucao, o modelo `all-MiniLM-L6-v2` sera baixado automaticamente.

## Exemplo de busca semantica

Coloque arquivos PDF e TXT em `data/raw/` e execute:

```bash
.venv/bin/python scripts/semantic_search_example.py data/raw "consulta de exemplo"
```

O script:
- carrega os documentos
- divide os textos em partes menores
- gera embeddings
- compara a consulta com os chunks usando similaridade de cosseno
- retorna os resultados mais relevantes

## Exemplo de classificacao

Execute:

```bash
.venv/bin/python scripts/classification_example.py
```

O script:
- cria um pequeno conjunto de textos com labels manuais
- gera embeddings para esses textos
- treina um modelo simples com `scikit-learn`
- avalia o modelo com acuracia, precisao, recall e F1-score

Observacao:
em um projeto real, esses labels viriam de documentos ou chunks anotados por voce.

## Exemplo de deteccao de anomalias

Execute:

```bash
.venv/bin/python scripts/anomaly_detection_example.py
```

O script:
- cria um pequeno conjunto de textos
- gera embeddings para cada texto
- aplica `Isolation Forest`
- marca os textos mais fora do padrao como `anomalia`

Observacao:
o parametro `contamination` controla a proporcao esperada de anomalias no conjunto.

## Demonstracao intermediaria

Execute:

```bash
.venv/bin/python scripts/intermediate_demo.py
```

O script mostra no mesmo fluxo:
- busca semantica
- classificacao
- deteccao de anomalias

Ele usa um pequeno conjunto de documentos de exemplo e imprime os resultados de cada etapa.

## API

Execute:

```bash
source .venv/bin/activate
uvicorn semantic_docs.api.app:app --reload
```

Endpoints principais:

- `GET /health`
- `GET /status`
- `POST /index`
- `POST /search`
- `POST /anomalies`
- `GET /demo/intermediate`

Documentacao interativa:

- `http://127.0.0.1:8000/docs`

## Arquitetura detalhada

Veja [docs/system_architecture.md](docs/system_architecture.md).

## Documentacao do projeto ate a semana 4

Veja [docs/project_documentation_week_1_to_4.md](docs/project_documentation_week_1_to_4.md).

## Relatorio de progresso ate a semana 4

Veja [docs/progress_report_week_1_to_4.md](docs/progress_report_week_1_to_4.md).
