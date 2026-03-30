# Relatorio de Progresso - Semanas 1 a 4

## 1. Visao geral

Este relatorio apresenta o progresso do projeto final ate a semana 4. O foco desta fase foi
construir a base do sistema para ingestao e exploracao de documentos, cobrindo:

- definicao do dominio
- aquisicao inicial de dados
- pre-processamento
- arquitetura inicial
- embeddings
- busca semantica
- mecanismos de controle de qualidade

## 2. Dominio do projeto

O dominio escolhido para o projeto foi:

- `documentacao tecnica e materiais introdutorios de Ciencia de Dados, Machine Learning e Inteligencia Artificial`

Esse dominio foi escolhido por tres motivos principais:

1. Ha disponibilidade de documentos de acesso aberto.
2. O conteudo textual e rico o suficiente para validar embeddings e busca semantica.
3. O dominio e adequado para experimentar classificacao, deteccao de anomalias e futuras etapas de clusterizacao.

O objetivo dentro desse dominio e permitir que um usuario consiga navegar em uma colecao de
documentos tecnicos por significado, e nao apenas por palavras exatas.

## 3. Aquisicao de dados

Nesta etapa inicial, a aquisicao de dados foi planejada para usar **documentos de acesso aberto**,
em conformidade com o PDF do capstone.

O pipeline atual aceita dois formatos:

- `PDF`
- `TXT`

O projeto ja contem uma estrutura de entrada em:

- [data/raw](../data/raw)

Nessa fase, foi utilizado um documento de exemplo em PDF para validar o pipeline de ingestao:

- [sample_documents.pdf](../data/raw/sample_documents.pdf)

O processo de aquisicao atual segue esta logica:

1. selecionar documentos abertos dentro do dominio escolhido
2. armazenar os arquivos em `data/raw`
3. carregar os arquivos no pipeline
4. extrair o texto para processamento posterior

## 4. Pre-processamento

O pre-processamento implementado ate a semana 4 cobre quatro etapas principais.

### 4.1 Leitura de documentos

O sistema ja consegue ler:

- arquivos `PDF`
- arquivos `TXT`

Arquivos principais:

- [pdf_loader.py](../src/semantic_docs/loaders/pdf_loader.py)
- [txt_loader.py](../src/semantic_docs/loaders/txt_loader.py)
- [document_loader.py](../src/semantic_docs/loaders/document_loader.py)

### 4.2 Extracao de texto

Depois do carregamento, o sistema extrai o texto bruto dos documentos.

No caso dos PDFs, o pipeline atual funciona corretamente para documentos com texto embutido.
PDFs escaneados ainda nao possuem OCR nesta fase.

### 4.3 Normalizacao basica

Antes da geracao dos embeddings, o texto passa por uma limpeza simples:

- remocao de espacos desnecessarios
- remocao de linhas vazias
- organizacao minima do conteudo textual

### 4.4 Divisao em partes menores

Textos longos sao divididos em partes menores para melhorar a geracao de embeddings e a busca
semantica.

Arquivo principal:

- [text_chunker.py](../src/semantic_docs/processing/text_chunker.py)

Essa etapa utiliza:

- `chunk_size`
- `overlap`

Objetivo:

- preservar contexto
- evitar que documentos longos sejam tratados como um bloco unico

Limitacao atual:

- a divisao ainda e feita por caracteres, entao algumas palavras podem ser cortadas entre chunks

## 5. Arquitetura inicial

A arquitetura inicial do sistema foi estruturada de forma modular.

Documento de apoio:

- [system_architecture.md](system_architecture.md)

### 5.1 Componentes principais

#### Carregamento de documentos

Responsavel por:

- ler arquivos `PDF` e `TXT`
- transformar arquivos em texto bruto

#### Processamento

Responsavel por:

- limpar o texto
- dividir documentos em partes menores

#### Embeddings

Responsavel por:

- converter texto em vetores numericos
- usar `Sentence Transformers`

Modelo utilizado:

- `sentence-transformers/all-MiniLM-L6-v2`

#### Retrieval

Responsavel por:

- comparar embeddings com `similaridade de cosseno`
- retornar os chunks mais relevantes para uma consulta

#### Controle de qualidade

Responsavel por:

- classificacao com `scikit-learn`
- deteccao de anomalias com `Isolation Forest`

#### API minima

Responsavel por:

- expor a indexacao
- expor a busca semantica
- expor a deteccao de anomalias
- expor uma demonstracao intermediaria em formato HTTP

### 5.2 Fluxo inicial do sistema

O fluxo atual pode ser resumido assim:

```text
documentos -> carregamento -> extracao de texto -> chunking -> embeddings -> busca/analise -> resultados
```

## 6. Progresso tecnico ate a semana 4

### 6.1 Embeddings

Foi integrada a geracao de embeddings com `Sentence Transformers`.

Arquivo principal:

- [sentence_transformer_embedder.py](../src/semantic_docs/embeddings/sentence_transformer_embedder.py)

### 6.2 Busca semantica

Ja foi implementada busca semantica com:

- embeddings da consulta
- embeddings dos chunks
- `similaridade de cosseno`

Arquivo principal:

- [semantic_search.py](../src/semantic_docs/retrieval/semantic_search.py)

### 6.3 Classificacao

Ja foi implementado um classificador simples com:

- `LogisticRegression`
- treino sobre embeddings
- metricas de avaliacao

Arquivo principal:

- [document_classifier.py](../src/semantic_docs/ml/document_classifier.py)

### 6.4 Deteccao de anomalias

Ja foi implementada a deteccao de anomalias com:

- `Isolation Forest`

Arquivo principal:

- [anomaly_detector.py](../src/semantic_docs/ml/anomaly_detector.py)

### 6.5 Demonstracao intermediaria

Ja existe uma demonstracao integrada que mostra:

- busca semantica
- classificacao
- deteccao de anomalias

Arquivos principais:

- [intermediate_demo.py](../src/semantic_docs/demo/intermediate_demo.py)
- [intermediate_demo.py](../scripts/intermediate_demo.py)

## 7. Estado atual da API

Como o PDF do capstone menciona `CLI e API` no pipeline de ingestao, foi adicionada uma API minima.

Arquivo principal:

- [app.py](../src/semantic_docs/api/app.py)

Endpoints atuais:

- `GET /health`
- `GET /status`
- `POST /index`
- `POST /search`
- `POST /anomalies`
- `GET /demo/intermediate`

## 8. Limitacoes atuais

Apesar do progresso, ainda existem limitacoes esperadas para esta fase:

- nao ha banco vetorial persistente
- nao ha clusterizacao
- nao ha visualizacao interativa
- a classificacao usa dados de exemplo, nao um conjunto rotulado real do dominio
- o chunking ainda e simples
- nao ha OCR para PDFs escaneados

## 9. Conclusao do progresso

Ate a semana 4, o projeto ja possui uma base funcional e modular para ingestao e exploracao
de documentos. O sistema ja atende os principais objetivos iniciais do capstone nesta fase:

- carregar documentos
- extrair texto
- gerar embeddings
- executar busca semantica
- aplicar controle de qualidade
- expor uma API minima

Como proximos passos naturais, o projeto pode evoluir para:

- armazenamento vetorial persistente
- clusterizacao
- visualizacao interativa
- interface de usuario
- integracao final do sistema
