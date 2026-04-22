# Final Delivery Metrics and Evidence

This document consolidates what the system delivers, which metrics are available, how each metric should be interpreted, and which evidence can be extracted for the final capstone report.

## Delivery Summary

The delivered system covers the full document analysis flow:

- PDF and TXT ingestion
- text chunking with overlap
- local embeddings with Sentence Transformers
- persistent local vector storage
- semantic search by similarity
- cluster analysis with automatic topic summaries
- quality analysis with weak supervision and logistic regression
- anomaly detection with Isolation Forest
- FastAPI endpoints
- multipage web dashboard
- Docker execution for reproducible startup

## Docker Status

The project is dockerized.

Available files:

- `Dockerfile`
- `docker-compose.yml`
- `.dockerignore`

Standard execution:

```bash
docker compose up --build
```

Main URLs:

- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- Dashboard overview: `http://localhost:8000/dashboard/overview`
- Dashboard indexing: `http://localhost:8000/dashboard/indexing`
- Dashboard search: `http://localhost:8000/dashboard/search`
- Dashboard analysis: `http://localhost:8000/dashboard/analysis`
- Health check: `http://localhost:8000/health`

## Capstone Requirement Coverage

This section maps the capstone PDF requirements to the delivered system.

### Main project goals from the PDF

The PDF states four primary goals:

1. transform documents into vector representations
2. create a searchable knowledge base
3. allow visual exploration of relationships between documents
4. implement quality control and self-discovery mechanisms

Coverage in this project:

| Capstone goal | Delivered in the project | Evidence |
| --- | --- | --- |
| Transform documents into vector representations | Yes | local embeddings generated with Sentence Transformers during indexing |
| Create a searchable knowledge base | Yes | persistent vector store plus semantic search endpoint and dashboard |
| Visual exploration of document relationships | Yes | cluster map, PCA projection, topic legend, selected-point inspection |
| Quality control and self-discovery | Yes | logistic-regression quality module plus Isolation Forest anomaly detection |

### Main system requirements from the PDF

| PDF requirement | Expected by capstone | Delivered status | Notes for the report |
| --- | --- | --- | --- |
| Document ingestion pipeline | CLI and API, PDF and TXT, local embedding model | Delivered | CLI script, FastAPI endpoints, PDF/TXT loaders, Sentence Transformers |
| Knowledge base storage | vector database and metadata storage | Delivered | persistent local vector store with metadata and cached analyses; in the report describe it as a local persistent vector storage layer |
| Exploration interface | interactive cluster visualization and semantic search | Delivered | multipage dashboard with search page and cluster map |
| Quality control | anomaly detection and quality classification | Delivered | Isolation Forest and logistic regression with weak supervision |

### Learning objectives from the PDF

| Learning objective in the PDF | Covered in the project | Evidence to mention |
| --- | --- | --- |
| Apply text embeddings | Yes | embedding generation during indexing |
| Unsupervised learning for clustering and visualization | Yes | K-Means, PCA, silhouette score |
| Supervised learning for quality assessment | Yes | logistic regression, confusion matrix, accuracy, precision, recall, F1-score |
| Full ML pipeline from ingestion to interface | Yes | upload to dashboard, API, persistent storage, analysis pages |
| Practical NLP and visualization experience | Yes | semantic search, topic labels, 2D cluster map |

### Domain requirement from the PDF

The PDF says the corpus must be open-access.

What to state in the report:

- the system supports any domain, but the indexed documents used for the final academic demonstration should be open-access
- if you used a private or copyrighted file during development, replace it with an open document set in the final screenshots and final evaluation

## Frontend Field Guide

This section explains what each visible field in the dashboard returns and what screenshot should be captured for the final report.

### Shared sidebar

Fields shown on all pages:

- `Status`
  Returns whether the pipeline is indexed or not.
  Source: `GET /status`
- `Documents`
  Returns the number of loaded documents.
  Source: `GET /status`
- `Chunks`
  Returns the number of generated chunks currently available in the pipeline.
  Source: `GET /status`
- `Model`
  Returns the embedding model name currently configured.
  Source: `GET /status`
- `Current Sources`
  Returns a short list of indexed document sources.
  Source: `GET /status`
- `Saved Analyses`
  Returns the cached analysis names already persisted, such as `overview`, `clusters`, `quality`, `anomalies`.
  Source: `GET /status`
- `Vector index`
  Returns the path of the persistent vector store.
  Source: `GET /status`

Recommended screenshot:

- one print of the sidebar after indexing and after at least one full analysis has been generated

### Overview page

Main blocks:

- `Consolidated status`
  Returns summary cards based on the current backend state and saved overview
- `Latest recorded analysis`
  Returns the latest cached high-level analysis summary
- `Recommended flow`
  Returns static guidance for the usage order of the system

Recommended screenshots:

- one print of the full Overview page after indexing
- one print of the `Latest recorded analysis` cards after running the full analysis

### Indexing page

Input fields:

- `PDF or TXT file`
  Accepts a local `.pdf` or `.txt` file
  Action: uploads the selected file to `POST /index-file`
- `Index file`
  Executes the indexing pipeline

Returned fields in `Latest indexing summary`:

- indexed file or directory reference
- `documents_indexed`
- `chunks_indexed`
- `embedding_dimension`
- `vector_store_path`

What this page proves in the report:

- document ingestion exists
- PDF/TXT support exists
- embeddings are being generated
- vector storage is persistent

Recommended screenshots:

- one print before indexing, showing file selection
- one print after indexing, showing the summary cards

### Search page

Input fields:

- `Semantic query`
  The natural-language query used for retrieval
- `Minimum similarity`
  Lower threshold for accepted results
- `Search corpus`
  Calls `POST /search`

Returned fields in each result card:

- `source`
- `chunk_id`
- `similarity score`
- passage text preview

What this page proves in the report:

- the knowledge base is searchable
- retrieval is semantic, not exact keyword matching only
- ranking is based on embedding similarity

Recommended screenshots:

- one print of the search form with a domain query
- one print of retrieved passages showing similarity values

### Analysis page

Input fields:

- `Search block query`
  Query used only for the overview search block inside the analysis page
- `Minimum similarity`
  Lower threshold for the search block results
- `Update overview`
  Rebuilds the integrated analysis view

Returned fields in `Analytical summary`:

- summary cards for query, topics, evaluated items, anomalies, or equivalent high-level indicators

Returned fields in `Cluster map`:

- 2D points projected from embeddings
- cluster assignment per point
- selected-point text preview
- cluster legend with topic names

Returned fields in `Classifier performance`:

- `Model`
- `Strategy`
- `Classes`
- `Items`
- metric chart with `Accuracy`, `Precision`, `Recall`, `F1-Score`
- `Confusion matrix`
- predicted class distribution

Returned fields in `Identified topics`:

- cluster name
- cluster id
- representative terms
- item count

Returned fields in `Quality control`:

- predicted label
- heuristic label
- quality score
- confidence
- reasons
- text preview

Returned fields in `Detected anomalies`:

- anomaly label
- anomaly score
- decision score
- source
- chunk id
- text preview

Returned fields in `Search used in the overview`:

- source
- chunk id
- similarity score
- retrieved text preview

What this page proves in the report:

- unsupervised learning is implemented
- visual exploration is implemented
- supervised quality evaluation is implemented
- anomaly detection is implemented
- integrated pipeline output is available in one interface

Recommended screenshots:

- one print of the full analysis page
- one print focused on the cluster map and topic legend
- one print focused on classifier metrics and confusion matrix
- one print focused on quality control items
- one print focused on detected anomalies

## Screenshot Checklist for the Final Report

Use this exact checklist while collecting prints:

1. Docker running successfully or terminal command with service up
2. `GET /health` responding successfully
3. Overview page after indexing
4. Indexing page with final summary cards
5. Search page with retrieved passages and similarity values
6. Analysis page with analytical summary
7. Cluster map with legend
8. Classifier metrics block
9. Confusion matrix, when available
10. Quality control list
11. Detected anomalies list
12. Swagger or API route list

## Current Corpus Analysis

This section records the real analysis generated from the current file in `data/raw`.

Analyzed file:

- `data/raw/TRABALHO DE CONCLUSAO DE CURSO VERSAO FINAL- FRANKLIN.pdf`

Execution method used:

```bash
.venv/bin/python scripts/final_analysis_example.py data/raw "gestao de documentos eletronicos"
```

Generated output:

- `data/processed/final_analysis_report.json`

### Real indexing results

- indexed documents: `1`
- generated chunks: `391`
- embedding dimension: `384`
- embedding model: `sentence-transformers/all-MiniLM-L6-v2`

### Real search results

Query used:

- `gestao de documentos eletronicos`

Search output:

- returned passages: `5`
- best similarity score: `0.7190`
- second similarity score: `0.7136`
- third similarity score: `0.7112`

Interpretation:

- the search correctly recovered passages directly related to GED, document management, and information flow
- this is evidence that the semantic retrieval layer is functioning for the current corpus

Representative retrieved passages:

- chunk `97`: GED and the reduction of physical-document overload
- chunk `246`: advantages of electronic document management
- chunk `352`: documentary cycle and electronic document management flow

Recommended screenshot:

- capture the Search page with the query, similarity threshold, and the first three returned passages visible

### Real cluster analysis results

- discovered clusters: `4`
- silhouette score: `0.0663`

Identified topics:

- cluster `0`: `quadro, figura, dissertações`
- cluster `1`: `engenharia, teses, pesquisa`
- cluster `2`: `documentos, ged, informação`
- cluster `3`: `bibliotecas, biblioteca, informação`

Items per cluster:

- cluster `0`: `18`
- cluster `1`: `100`
- cluster `2`: `167`
- cluster `3`: `106`

Interpretation:

- the system found four thematic groups in the document chunks
- the silhouette score is low, which indicates weak separation between groups
- this is coherent with the fact that the corpus currently contains only one academic document split into many related chunks
- in the final report, state that clustering was technically successful but the current corpus has limited thematic diversity

Recommended screenshot:

- capture the cluster map with the topic legend visible

### Real quality-analysis results

- model: `Logistic Regression`
- strategy: `Weak Supervision with Embeddings`
- evaluated items: `391`
- average heuristic quality score: `0.3749`
- average prediction confidence: `0.9643`
- predicted label distribution: `391` items in `review`

Classifier evaluation on train/test split:

- Accuracy: `0.9615`
- Precision: `0.9246`
- Recall: `0.9615`
- F1-Score: `0.9427`

Confusion matrix:

```text
Predicted -> alta_qualidade | revisar
Actual alta_qualidade -> 0 | 5
Actual revisar -> 0 | 125
```

Interpretation:

- the classifier achieved high weighted metrics because the dataset is strongly dominated by the `revisar` class
- all predicted items in the full corpus ended up in the `revisar` class
- the confusion matrix shows that the model did not recover the minority class in the validation split
- in the final report, do not present these metrics as evidence of a balanced classifier; present them as evidence that the quality module is implemented, while also highlighting class imbalance in the current corpus

Recommended screenshots:

- capture the metrics block with Accuracy, Precision, Recall, and F1-Score
- capture the confusion matrix
- capture the quality-control list with label, confidence, and reasons

### Real anomaly-detection results

- analyzed items: `391`
- method: `Isolation Forest`

Top anomaly scores:

- chunk `376`: anomaly score `0.1164`, decision score `-0.0665`
- chunk `19`: anomaly score `0.1106`, decision score `-0.0606`
- chunk `20`: anomaly score `0.1075`, decision score `-0.0576`

Interpretation:

- these chunks are the farthest from the dominant document pattern
- the anomaly ranking is valid for internal comparison inside this corpus
- because the corpus contains only one source document, anomaly detection should be interpreted as local deviation among sections, not as deviation across many independent documents

Recommended screenshot:

- capture the anomaly list ordered by anomaly score

### Real summary for the final report

For the current corpus, the strongest evidence is:

- the ingestion pipeline works end to end
- embeddings are generated correctly
- semantic search returns domain-relevant chunks
- the system forms four thematic clusters
- the dashboard exposes quality metrics and anomaly ranking

For the limitations section of the final report, state:

- the current corpus contains only one source PDF
- cluster separability is low because the text sections are highly related
- the quality classifier is affected by class imbalance
- anomaly detection is useful here as intra-document deviation, not multi-document outlier detection

## Functional Scope Delivered

### 1. Indexing

Delivered behavior:

- upload of one PDF or TXT file through the dashboard
- text extraction using format-specific loaders
- chunk generation for downstream semantic processing
- embedding generation for documents and chunks
- persistence of vectors, metadata, and cached analyses on disk

Evidence to capture:

- indexed document count
- generated chunk count
- embedding dimension
- vector store path

Primary endpoints:

- `POST /index`
- `POST /index-file`
- `GET /status`

### 2. Semantic Search

Delivered behavior:

- semantic retrieval over indexed chunks
- ranked output by similarity
- configurable `top_k`
- configurable minimum similarity threshold

Metric available:

- similarity score per retrieved chunk

How to interpret:

- higher similarity means the chunk embedding is closer to the query embedding
- this is the main metric for retrieval relevance in the delivered system

Primary endpoint:

- `POST /search`

### 3. Cluster Analysis

Delivered behavior:

- K-Means clustering over embeddings
- automatic selection of the best cluster count within a configured range
- 2D projection using PCA
- topic labels built from TF-IDF terms near the cluster centroid

Metrics available:

- `cluster_count`
- `silhouette_score`

How to interpret:

- `cluster_count` is the number of discovered thematic groups
- `silhouette_score` measures separation and cohesion between clusters
- values closer to `1.0` indicate better separated groups
- values near `0.0` indicate overlap between groups
- negative values indicate poor grouping

Primary endpoint:

- `POST /clusters`

### 4. Quality Analysis

Delivered behavior:

- heuristic domain scoring for each item
- weak labels generated from domain-specific textual signals
- logistic regression trained on embeddings when there is enough class diversity
- per-item confidence and justification

Metrics available for the classifier:

- Accuracy
- Precision
- Recall
- F1-Score
- Confusion Matrix
- Classification Report

Auxiliary quality outputs:

- `quality_score`
- `confidence`
- `label_distribution`

How to interpret:

- `quality_score` is the heuristic score before the classifier prediction
- `confidence` is the predicted probability for the chosen class
- `Accuracy` measures total correct predictions
- `Precision` measures how reliable positive predictions are
- `Recall` measures how many relevant cases were recovered
- `F1-Score` balances precision and recall
- `Confusion Matrix` shows the distribution of hits and errors by class

Important limitation:

- classifier metrics only make sense when the corpus has enough samples and at least two classes
- when there is only one effective class, the system falls back to heuristic-only evaluation and the metric block is intentionally unavailable

Primary endpoint:

- `POST /quality`

### 5. Anomaly Detection

Delivered behavior:

- unsupervised anomaly detection with Isolation Forest
- ranking of items from most atypical to most normal
- anomaly score shown per item

Metrics available:

- `decision_score`
- `anomaly_score`
- anomaly label: `normal` or `anomaly`

How to interpret:

- higher `anomaly_score` means the item is farther from the dominant pattern
- `decision_score` is the raw normality score from the model
- the ranking is more informative than using a binary label alone

Primary endpoint:

- `POST /anomalies`

### 6. Integrated Overview

Delivered behavior:

- one endpoint and one dashboard page consolidating search, clusters, quality, and anomalies
- cached analysis persistence for later inspection

Included outputs:

- search block
- cluster summary
- quality summary
- anomaly summary
- current pipeline status

Primary endpoint:

- `POST /analysis/overview`

## Metrics by Module

| Module | Algorithm | Main metrics |
| --- | --- | --- |
| Search | cosine similarity over embeddings | similarity score |
| Clustering | K-Means + PCA | cluster count, silhouette score |
| Quality classification | logistic regression | accuracy, precision, recall, F1-score, confusion matrix |
| Anomaly detection | Isolation Forest | decision score, anomaly score |

## Evidence the Final Report Should Show

The final report should include screenshots or exported outputs for:

- indexed file and chunk totals
- search results with similarity values
- cluster map with identified topics
- quality panel with class distribution
- logistic regression metrics when available
- confusion matrix when available
- anomaly list ordered by anomaly score
- dashboard routes in execution
- health endpoint response
- Docker startup command and successful service exposure

## Suggested Final Report Structure

### 1. Objective

Explain that the system explores unstructured documents using local embeddings, vector retrieval, clustering, quality analysis, and anomaly detection.

### 2. Architecture Delivered

Describe the main layers:

- loaders
- processing
- embeddings
- storage
- retrieval
- analysis and ML
- services
- API
- dashboard

### 3. Analytical Methods Delivered

Describe each analytical block:

- semantic retrieval
- clustering
- quality classification
- anomaly detection

### 4. Metrics Used

State exactly:

- search: similarity score
- clustering: silhouette score
- quality classifier: accuracy, precision, recall, F1-score, confusion matrix
- anomalies: anomaly score and decision score

### 5. Limitations

State clearly:

- classifier metrics depend on sample diversity
- if the indexed dataset collapses into one class, the system correctly suppresses invalid evaluation metrics
- anomaly detection is unsupervised, so it indicates deviation from pattern, not business error by itself

### 6. Final Delivered Product

State that the final product includes:

- running API
- browser-based dashboard
- CLI analysis script
- persistent vector store
- Dockerized execution

## Commands for Evidence Collection

Start the containerized system:

```bash
docker compose up --build
```

Check health:

```bash
curl http://localhost:8000/health
```

Run a full analysis through the API:

```bash
curl -X POST http://localhost:8000/analysis/overview \
  -H "Content-Type: application/json" \
  -d '{"query":"machine learning embeddings","top_k":8,"min_score":0.6}'
```

Run the CLI report:

```bash
docker compose run --rm semantic-docs \
  python scripts/final_analysis_example.py data/raw "machine learning embeddings"
```

## Final Statement for the Report

The delivered system is not only a search interface. It is a complete semantic analysis pipeline with ingestion, vectorization, retrieval, clustering, quality evaluation, anomaly detection, API exposure, dashboard visualization, and containerized execution.
