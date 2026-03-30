# Documentacao do Projeto - Semanas 1 a 4

## 1. Escopo deste documento

Esta documentacao descreve **somente o que ja foi implementado no projeto ate a semana 4**,
com base no PDF do capstone usado como referencia local.

O projeto esta alinhado com os itens do cronograma do PDF:

- **Semanas 1-2:** configuracao, arquitetura, carregamento de documentos, embeddings
- **Semanas 3-4:** classificacao, deteccao de anomalias, busca, demonstracao intermediaria

## 2. Objetivo do projeto

Construir uma aplicacao para navegar em um grande corpus de documentos usando:

- embeddings
- busca semantica
- controle de qualidade com aprendizado de maquina

O objetivo geral do sistema, conforme o PDF, e:

- transformar documentos em representacoes vetoriais
- criar uma base pesquisavel
- permitir exploracao dos documentos
- implementar mecanismos de controle de qualidade

## 3. API era necessaria?

Sim. O PDF indica, nos requisitos principais do sistema, que o pipeline de ingestao deve ter:

- interface de linha de comando
- API

O projeto ja tinha uma interface de linha de comando por meio dos scripts em `scripts/`.
Para alinhar o repositorio ao PDF ate a semana 4, foi adicionada uma **API minima** com:

- indexacao de documentos
- busca semantica
- deteccao de anomalias
- endpoint de demonstracao intermediaria

## 4. Stack tecnica usada neste projeto

Stacks atualmente presentes no codigo:

- `Python 3.12`
- `Sentence Transformers`
- `PyTorch`
- `scikit-learn`
- `NumPy`
- `Pandas`
- `PyPDF`
- `FastAPI`
- `Uvicorn`

Observacao:

- o PDF menciona banco vetorial, clusterizacao e visualizacao interativa como parte do sistema completo
- esses itens ainda **nao foram implementados** porque estao fora do escopo das semanas 1 a 4

## 5. Estrutura atual do projeto

Raiz do projeto:

- [README.md](../README.md): guia rapido de uso
- [requirements.txt](../requirements.txt): dependencias principais
- [requirements-embeddings.txt](../requirements-embeddings.txt): dependencias de embeddings
- [pyproject.toml](../pyproject.toml): configuracao do pacote
- [data/raw](../data/raw): documentos de entrada
- [src/semantic_docs](../src/semantic_docs): codigo principal
- [scripts](../scripts): exemplos e execucao manual
- [docs/system_architecture.md](system_architecture.md): arquitetura resumida

Pacotes principais em `src/semantic_docs`:

- [loaders](../src/semantic_docs/loaders): leitura de PDF e TXT
- [processing](../src/semantic_docs/processing): limpeza e chunking
- [embeddings](../src/semantic_docs/embeddings): integracao com embeddings
- [retrieval](../src/semantic_docs/retrieval): busca semantica
- [ml](../src/semantic_docs/ml): classificacao e anomalias
- [demo](../src/semantic_docs/demo): demonstracao intermediaria
- [services](../src/semantic_docs/services): servico reutilizavel do pipeline
- [api](../src/semantic_docs/api): API HTTP

## 6. O que foi implementado

### 6.1 Configuracao do ambiente

Arquivos relacionados:

- [README.md](../README.md)
- [requirements.txt](../requirements.txt)
- [requirements-embeddings.txt](../requirements-embeddings.txt)
- [pyproject.toml](../pyproject.toml)

Foi configurado um ambiente em Python com dependencias para:

- leitura de documentos
- embeddings
- machine learning
- API

### 6.2 Arquitetura do sistema

Arquivo relacionado:

- [system_architecture.md](system_architecture.md)

A arquitetura atual segue um pipeline modular:

```text
documentos -> carregamento -> processamento -> embeddings -> busca/qualidade -> resultados
```

### 6.3 Carregamento de documentos

Arquivos relacionados:

- [pdf_loader.py](../src/semantic_docs/loaders/pdf_loader.py)
- [txt_loader.py](../src/semantic_docs/loaders/txt_loader.py)
- [document_loader.py](../src/semantic_docs/loaders/document_loader.py)

Capacidades implementadas:

- leitura de arquivos `PDF`
- leitura de arquivos `TXT`
- carregamento unificado de documentos a partir de um diretorio

### 6.4 Processamento inicial

Arquivo relacionado:

- [text_chunker.py](../src/semantic_docs/processing/text_chunker.py)

Capacidades implementadas:

- normalizacao simples do texto
- divisao em partes menores
- sobreposicao entre chunks

Observacao:

- o chunking atual e baseado em caracteres
- ele funciona para a fase atual, mas ainda pode quebrar palavras no meio

### 6.5 Integracao de embeddings

Arquivos relacionados:

- [sentence_transformer_embedder.py](../src/semantic_docs/embeddings/sentence_transformer_embedder.py)

Capacidades implementadas:

- uso de `Sentence Transformers`
- modelo `sentence-transformers/all-MiniLM-L6-v2`
- embeddings para textos, documentos, chunks e consultas

### 6.6 Busca semantica

Arquivo relacionado:

- [semantic_search.py](../src/semantic_docs/retrieval/semantic_search.py)

Capacidades implementadas:

- indexacao de chunks
- embeddings da consulta
- comparacao por `similaridade de cosseno`
- retorno dos chunks mais relevantes

### 6.7 Classificacao

Arquivo relacionado:

- [document_classifier.py](../src/semantic_docs/ml/document_classifier.py)

Capacidades implementadas:

- classificador simples com `LogisticRegression`
- treino sobre embeddings
- previsao
- probabilidades
- metricas basicas: accuracy, precision, recall e F1-score

Importante:

- a classificacao atual esta demonstrada sobre um conjunto pequeno e rotulado manualmente
- ainda nao existe pipeline de rotulacao real para documentos do dominio final

### 6.8 Deteccao de anomalias

Arquivo relacionado:

- [anomaly_detector.py](../src/semantic_docs/ml/anomaly_detector.py)

Capacidades implementadas:

- `Isolation Forest`
- identificacao de itens fora do padrao
- scores de decisao e de anomalia

### 6.9 Demonstracao intermediaria

Arquivos relacionados:

- [intermediate_demo.py](../src/semantic_docs/demo/intermediate_demo.py)
- [intermediate_demo.py](../scripts/intermediate_demo.py)

Capacidades implementadas:

- fluxo integrado de busca semantica
- classificacao
- deteccao de anomalias

## 7. API implementada

Arquivos relacionados:

- [app.py](../src/semantic_docs/api/app.py)
- [document_pipeline.py](../src/semantic_docs/services/document_pipeline.py)

### 7.1 Objetivo da API

Atender o requisito do PDF de possuir uma interface de API para o pipeline de ingestao
e para as operacoes principais ja implementadas ate a semana 4.

### 7.2 Endpoints atuais

#### `GET /health`

Retorna o estado basico da API.

Resposta esperada:

```json
{"status": "ok"}
```

#### `GET /status`

Retorna o estado atual do pipeline em memoria:

- se ja ha indexacao
- diretorio atual
- quantidade de documentos e chunks
- modelo de embeddings

#### `POST /index`

Carrega os documentos de um diretorio, processa o texto e gera embeddings.

Exemplo de body:

```json
{
  "data_directory": "data/raw"
}
```

#### `POST /search`

Executa busca semantica sobre os dados indexados.

Exemplo de body:

```json
{
  "query": "machine learning and data science",
  "top_k": 2
}
```

#### `POST /anomalies`

Executa deteccao de anomalias sobre os itens indexados.

Comportamento atual:

- se houver pelo menos 2 documentos, analisa documentos
- se houver menos de 2 documentos, analisa chunks

Exemplo de body:

```json
{
  "contamination": 0.2
}
```

#### `GET /demo/intermediate`

Retorna a demonstracao intermediaria em formato JSON.

## 8. Como executar o projeto

### 8.1 Ambiente

```bash
python3 -m venv .venv
source .venv/bin/activate
.venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip install -r requirements.txt
.venv/bin/pip install -r requirements-embeddings.txt
.venv/bin/pip install -e .
```

### 8.2 Exemplos CLI

Leitura de PDF:

```bash
python scripts/read_pdf_example.py data/raw/sample_documents.pdf
```

Leitura e chunking:

```bash
python scripts/read_and_chunk_example.py data/raw
```

Embeddings:

```bash
python scripts/generate_embeddings_example.py data/raw
```

Busca semantica:

```bash
python scripts/semantic_search_example.py data/raw "machine learning and data science"
```

Classificacao:

```bash
python scripts/classification_example.py
```

Deteccao de anomalias:

```bash
python scripts/anomaly_detection_example.py
```

Demonstracao integrada:

```bash
python scripts/intermediate_demo.py
```

### 8.3 Executar a API

```bash
source .venv/bin/activate
uvicorn semantic_docs.api.app:app --reload
```

Depois, a documentacao interativa padrao do FastAPI fica disponivel em:

- `http://127.0.0.1:8000/docs`

## 9. Estado atual frente ao PDF

### Itens atendidos ate a semana 4

- configuracao do ambiente
- arquitetura inicial
- carregamento de PDF e TXT
- integracao de embeddings locais
- CLI
- API minima
- busca semantica
- classificacao
- deteccao de anomalias
- demonstracao intermediaria

### Itens ainda nao implementados

Esses itens aparecem no PDF, mas pertencem ao sistema mais completo e nao estao prontos
neste repositorio ate a semana 4:

- banco de dados vetorial
- armazenamento persistente de metadados
- clusterizacao
- visualizacao interativa de clusters
- interface visual com Streamlit ou equivalente
- integracao final do sistema

## 10. Limitacoes atuais

- o projeto indexa documentos em memoria, sem persistencia vetorial
- o chunking ainda e simples e baseado em caracteres
- a classificacao atual usa dados de exemplo, nao rotulos reais do dominio final
- a API ainda e minima e nao cobre clusterizacao nem visualizacao
- PDFs escaneados sem texto embutido ainda nao possuem OCR

## 11. Resumo final

O projeto, no estado atual, cobre bem o escopo das **semanas 1 a 4** do capstone:

- ingestao inicial de documentos
- embeddings
- busca
- controle de qualidade
- demonstracao intermediaria

Com a adicao da API minima, o repositorio agora fica mais alinhado ao PDF tambem no item
de interface de ingestao por `CLI e API`.
