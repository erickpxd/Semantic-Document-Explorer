# Arquitetura do sistema

## Objetivo

Construir uma aplicacao interativa para navegar em documentos usando embeddings, busca semantica e aprendizado de maquina.

## Componentes principais

### 1. Carregamento de documentos

Responsabilidade:
- ler arquivos PDF e TXT
- extrair texto bruto
- guardar a origem do arquivo

Entrada:
- arquivos em `data/raw/`

Saida:
- lista de documentos em texto

### 2. Processamento de texto

Responsabilidade:
- limpar espacos desnecessarios
- dividir textos longos em partes menores
- preparar o texto para embeddings

Entrada:
- texto bruto dos documentos

Saida:
- partes menores de texto

### 3. Embeddings

Responsabilidade:
- transformar texto em vetores numericos
- usar `Sentence Transformers`

Entrada:
- documentos completos ou partes menores

Saida:
- representacoes vetoriais

### 4. Busca semantica

Responsabilidade:
- comparar embeddings com similaridade de cosseno
- encontrar documentos mais relevantes

Entrada:
- embedding da consulta
- embeddings dos documentos

Saida:
- ranking de resultados

### 5. Classificacao

Responsabilidade:
- usar um modelo simples com `scikit-learn`
- prever relevancia, categoria ou qualidade

Entrada:
- embeddings e rotulos

Saida:
- previsoes do modelo

### 6. Deteccao de anomalias

Responsabilidade:
- identificar documentos fora do padrao
- usar `Isolation Forest` ou metodo similar

Entrada:
- embeddings dos documentos

Saida:
- documentos marcados como anomalias

### 7. Demonstracao intermediaria

Responsabilidade:
- mostrar exemplos prontos de busca e analise
- facilitar validacao do projeto

Entrada:
- documentos processados
- resultados dos modelos

Saida:
- exemplos reproduziveis

## Fluxo de dados

```text
1. Arquivos entram em data/raw/
2. O loader le os arquivos e extrai o texto
3. O processing limpa e divide o texto
4. O embeddings transforma texto em vetores
5. O retrieval compara vetores e retorna documentos parecidos
6. O ml classifica documentos e detecta anomalias
7. O demo mostra os resultados ao usuario
```

## Estrutura de codigo sugerida

```text
src/semantic_docs/
├── loaders/
├── processing/
├── embeddings/
├── retrieval/
├── ml/
└── demo/
```

