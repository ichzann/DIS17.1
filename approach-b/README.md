# E-commerce Search Engine: Approach B

Semantic product search. Products and queries are expanded with an LLM, encoded with an embedding model and matched by cosine similarity in Elasticsearch.

Based on the course template. The API endpoints and response format are unchanged.

## Pipeline

1. `make_sample.py` creates a small test set from the full data (50 queries, about 3,200 products).
2. `expand.py` sends products and queries in batches to the TH Köln LLM API and writes one short text per item.
3. `/index` builds a text per product (title, description, expansion), encodes it and stores the vector in Elasticsearch.
4. `/ranking` expands the query, encodes it and returns the 100 nearest products.
5. `create_run_file.py` writes a run file in TREC format, `evaluate.py` computes NDCG@100 and Recall@100.

## Files

| File | Purpose |
| --- | --- |
| `app.py` | Web service with indexing and search. |
| `expand.py` | LLM expansion of products and queries. |
| `make_sample.py` | Creates the small test set. |
| `create_run_file.py` | Creates a run file from the service. |
| `evaluate.py` | Scores a run file against qrels. |
| `data/` | Product data, queries, qrels and expansions. Not tracked by git. |

## Setup

Requires Python 3.11 or newer and a running Elasticsearch instance.

```bash
pip install -r requirements.txt
cp .env.example .env
```

Add the API key to `.env`. The other variables are explained in `.env.example`.

Expected files in `data/`: `collection.trec`, `queries.tsv`, `dev.qrels`.

## Usage

```bash
python make_sample.py
python expand.py docs data/sample_collection.trec data/doc_expansions.tsv
python expand.py queries data/sample_queries.tsv data/query_expansions.tsv
python app.py
curl localhost:8000/index
python create_run_file.py data/sample_queries.tsv runs/run.txt my_run
python evaluate.py data/sample.qrels runs/run.txt
```

`expand.py` can be stopped and started again. Items that are already in the output file are skipped.

## Settings

| Variable | Meaning |
| --- | --- |
| `USE_DOC_EXPANSION` | Add the LLM text to the product before encoding. |
| `USE_QUERY_EXPANSION` | Add the LLM text to the query before encoding. |
| `EMBEDDING_MODEL` | Embedding model from Hugging Face. |
| `EMBEDDING_DIMS` | Length of the stored vectors. |
| `LLM_MODEL` | Model used by the TH Köln API. |

## REST endpoints

| Method | Path | Explanation |
| --- | --- | --- |
| GET | `/health` | Checks that the service is running. |
| GET | `/index` | Builds the search index from the product data. |
| GET | `/ranking?query=<string>` | Returns the ranked results for a query. |
