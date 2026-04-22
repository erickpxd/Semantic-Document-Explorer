# Semantic Document Explorer

Aplicação em Python para exploração semântica de documentos com **embeddings locais**, **busca vetorial**, **clusterização**, **análise de qualidade**, **detecção de anomalias**, **API FastAPI** e **dashboard web**.

Este projeto atende ao capstone com um fluxo completo de ponta a ponta:

- ingestão de arquivos PDF e TXT
- chunking e preparação textual
- geração de embeddings com Sentence Transformers
- persistência de índice vetorial em disco
- busca semântica por similaridade
- agrupamento automático de documentos/chunks
- classificação de qualidade no domínio
- detecção de itens fora do padrão
- API HTTP e interface web para exploração

---

## Visão geral da solução

```text
Documentos (PDF/TXT)
        ↓
Loaders
        ↓
Pré-processamento e chunking
        ↓
Embeddings locais
        ↓
Armazenamento vetorial persistente
        ↓
Busca semântica
        ↓
Clusterização + projeção 2D
        ↓
Classificação de qualidade + anomalias
        ↓
API FastAPI + Dashboard
```

---

## Arquitetura do projeto

### Camadas principais

- **Loaders**: leitura de documentos PDF e TXT
- **Processing**: limpeza e divisão do conteúdo em chunks
- **Embeddings**: vetorização com Sentence Transformers
- **Storage**: persistência local do índice vetorial
- **Retrieval**: busca semântica baseada em similaridade
- **Analysis / ML**: clusters, qualidade e anomalias
- **Services**: orquestração do pipeline principal
- **API**: endpoints REST e dashboard em FastAPI

### Estrutura de diretórios

```text
.
├── data/
│   ├── raw/                  # documentos de entrada
│   └── processed/            # saídas e índice vetorial persistido
├── docs/                     # documentos de apoio do capstone
├── scripts/                  # execução por linha de comando
├── src/
│   └── semantic_docs/
│       ├── analysis/
│       ├── api/
│       ├── embeddings/
│       ├── loaders/
│       ├── ml/
│       ├── models/
│       ├── processing/
│       ├── retrieval/
│       ├── services/
│       └── storage/
├── tests/
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── requirements-embeddings.txt
```

---

## Requisitos

### Execução local sem Docker

- Python 3.12+
- pip
- ambiente virtual recomendado

### Execução com Docker

- Docker
- Docker Compose plugin

---

## Como executar com Docker

### 1. Build da imagem

```bash
docker build -t semantic-document-explorer .
```

### 2. Subir a API e o dashboard

```bash
docker run --rm \
  -p 8000:8000 \
  -v "$(pwd)/data:/app/data" \
  semantic-document-explorer
```

A aplicação ficará disponível em:

- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- Dashboard: `http://localhost:8000/dashboard`
- Health check: `http://localhost:8000/health`

### 3. Usando Docker Compose

```bash
docker compose up --build
```

Para rodar em segundo plano:

```bash
docker compose up --build -d
```

Para parar:

```bash
docker compose down
```

---

## Como executar a análise final via Docker

O comando abaixo roda o script principal do capstone usando a pasta `data/raw` montada do host:

```bash
docker run --rm \
  -v "$(pwd)/data:/app/data" \
  semantic-document-explorer \
  python scripts/final_analysis_example.py data/raw "machine learning embeddings"
```

Saídas esperadas:

- `data/processed/vector_store/`
- `data/processed/final_analysis_report.json`

---

## Como executar localmente sem Docker

### 1. Criar e ativar ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instalar dependências

```bash
pip install --upgrade pip setuptools wheel
pip install torch
pip install -r requirements.txt
pip install -r requirements-embeddings.txt
pip install -e .
```

### 3. Subir a API

```bash
uvicorn semantic_docs.api.app:app --reload
```

### 4. Executar o script de análise

```bash
python scripts/final_analysis_example.py data/raw "machine learning embeddings"
```

---

## Fluxos disponíveis

## API

Endpoints principais:

- `GET /health`
- `GET /status`
- `POST /index`
- `POST /index-file`
- `POST /search`
- `POST /anomalies`
- `POST /clusters`
- `POST /quality`
- `POST /analysis/overview`
- `GET /analysis/cache/{name}`
- `GET /dashboard`
- `GET /dashboard/overview`
- `GET /dashboard/indexing`
- `GET /dashboard/search`
- `GET /dashboard/analysis`

## Script principal

Arquivo:

```bash
scripts/final_analysis_example.py
```

Uso:

```bash
python scripts/final_analysis_example.py <diretorio_de_documentos> <consulta>
```

Exemplo:

```bash
python scripts/final_analysis_example.py data/raw "deep learning e embeddings"
```

---

## Entrada e saída de dados

### Entrada

A pasta de entrada padrão é:

```text
data/raw/
```

Tipos suportados:

- `.pdf`
- `.txt`

### Saída

As saídas do processamento são gravadas em:

```text
data/processed/
```

Arquivos e pastas relevantes:

- `data/processed/vector_store/` → índice vetorial persistido
- `data/processed/final_analysis_report.json` → relatório consolidado da análise

---

## Modelo de embeddings

O projeto usa por padrão:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Observações importantes:

- na primeira execução, o modelo pode ser baixado automaticamente
- o cache do modelo fica persistido no container quando você usa `docker compose`
- a busca semântica depende desse modelo para indexação e consulta

---

## Exemplo de uso da API

### Indexar documentos de um diretório

```bash
curl -X POST http://localhost:8000/index \
  -H "Content-Type: application/json" \
  -d '{"data_directory":"data/raw"}'
```

### Buscar semanticamente

```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query":"machine learning embeddings","top_k":5,"min_score":0.0}'
```

### Rodar análise consolidada

```bash
curl -X POST http://localhost:8000/analysis/overview \
  -H "Content-Type: application/json" \
  -d '{"query":"machine learning embeddings","top_k":5,"min_score":0.0,"contamination":0.2,"min_clusters":2,"max_clusters":8,"top_terms":5}'
```

---

## Tecnologias utilizadas

- Python 3.12
- FastAPI
- Uvicorn
- Sentence Transformers
- PyTorch
- NumPy
- Pandas
- scikit-learn
- PyPDF
- pytest

---

## Validação recomendada

Depois de instalar localmente, você pode validar o projeto com:

```bash
pytest -q
python -m compileall src scripts tests
```

---

## Problemas comuns

### O modelo de embeddings não carrega

Verifique se as dependências foram instaladas corretamente e se o ambiente possui acesso para baixar o modelo na primeira execução.

### Nenhum documento foi indexado

Confirme se há arquivos `.pdf` ou `.txt` dentro de `data/raw/`.

### A API inicia, mas a busca falha

Isso normalmente indica que o índice ainda não foi criado. Rode primeiro o endpoint `/index` ou o script de análise.

### Os resultados antigos continuam aparecendo

O índice persistido fica em `data/processed/vector_store/`. Se quiser recomeçar do zero, remova essa pasta antes de reindexar.

---

## Resumo técnico para apresentação

Você pode descrever o projeto assim:

> O Semantic Document Explorer é uma aplicação de exploração semântica de documentos que realiza ingestão de PDFs e TXTs, gera embeddings locais com Sentence Transformers, persiste um índice vetorial em disco e fornece busca semântica, clusterização, análise de qualidade e detecção de anomalias por meio de uma API FastAPI e de um dashboard web.

---

## Autor e contexto

Projeto estruturado para o capstone de navegação semântica e exploração documental com foco em processamento local, persistência vetorial e análise automatizada.
