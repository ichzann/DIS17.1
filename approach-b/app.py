"""Search microservice.

API configuration is in ``config/api-conf.yaml``.

Usage:
    python app.py
    OR
    uvicorn app:app --host 0.0.0.0 --port 8000 --reload
"""

import os
from pathlib import Path
from typing import Annotated, Any, Dict

import uvicorn
import yaml
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from starlette import status
from fastapi.responses import PlainTextResponse, RedirectResponse

from models import RetrievalResponse, RunRetrievalResponse
from elasticsearch import Elasticsearch, helpers
from sentence_transformers import SentenceTransformer

from expand import expand_queries_batch, expand_queries_listing_batch, prepare_description

load_dotenv()

CONFIG_PATH = Path(__file__).parent / "config" / "api-conf.yaml"


def load_config(path: Path) -> Dict[str, Any]:
    """Loads the API configuration from a YAML file.

    Args:
        path: YAML file path.

    Raises:
        FileNotFoundError: If the YAML file does not exist.

    Returns:
        A dictionary containing the API configuration.
    """
    if not path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {path}")

    with path.open(encoding="utf-8") as file:
        return yaml.safe_load(file)["api"]


config = load_config(CONFIG_PATH)


app = FastAPI(
    title=config["title"],
    summary=config.get("summary"),
    description=config["description"],
    version=config["version"],
    contact=config.get("contact"),
    openapi_tags=config.get("tags"),
    docs_url=config["docs"]["swagger_ui"],
    redoc_url=config["docs"]["redoc"],
    openapi_url=config["docs"]["openapi_json"],
)

API_KEY = os.environ.get("ELASTICSEARCH_API_KEY")
ES_URL = os.environ.get("ELASTICSEARCH_URL", "http://localhost:9200")
if API_KEY:
    es_client = Elasticsearch(ES_URL, headers={"X-API-Key": API_KEY})
else:
    es_client = Elasticsearch(ES_URL)

ES_INDEX_NAME = os.environ.get("INDEX_NAME", "products")
ES_COLLECTION_PATH = os.environ.get("COLLECTION_PATH", "data/collection.trec")
QUERY_PATH = os.environ.get("QUERY_PATH", "data/queries.tsv")
DOC_EXPANSION_PATH = os.environ.get("DOC_EXPANSION_PATH", "data/doc_expansions.tsv")
QUERY_EXPANSION_PATH = os.environ.get("QUERY_EXPANSION_PATH", "data/query_expansions.tsv")
USE_DOC_EXPANSION = os.environ.get("USE_DOC_EXPANSION", "true") == "true"
USE_QUERY_EXPANSION = os.environ.get("USE_QUERY_EXPANSION", "true") == "true"
LISTING_EXPANSION_PATH = os.environ.get("LISTING_EXPANSION_PATH", "data/query_listings.tsv")
LISTING_WEIGHT = float(os.environ.get("LISTING_WEIGHT", "0"))
EMBEDDING_MODEL = os.environ.get("EMBEDDING_MODEL", "Qwen/Qwen3-Embedding-0.6B")
EMBEDDING_DIMS = int(os.environ.get("EMBEDDING_DIMS", "1024"))

MAX_DESCRIPTION_WORDS = 150
NUM_RESULTS = 100
BATCH_SIZE = 16
QUERY_PROMPT = "Instruct: Given a product search query, retrieve relevant products\nQuery: "

model = SentenceTransformer(
    EMBEDDING_MODEL,
    truncate_dim=EMBEDDING_DIMS,
    model_kwargs={"torch_dtype": "float16"},
)
model.max_seq_length = 256


def read_tsv(path):
    rows = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as file:
            for line in file:
                parts = line.rstrip("\n").split("\t", 1)
                if len(parts) == 2:
                    rows[parts[0]] = parts[1]
    return rows


def read_collection(path):
    docs = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            parts = line.rstrip("\n").split("\t")
            docs.append((parts[0], parts[1], parts[2]))
    return docs


def build_doc_text(title, description, expansion):
    short_description = prepare_description(description, MAX_DESCRIPTION_WORDS)
    text = title + "."
    if USE_DOC_EXPANSION and expansion:
        text = text + " " + expansion
    return text + " " + short_description


def load_query_expansions(path):
    queries = read_tsv(QUERY_PATH)
    expansions = read_tsv(path)
    expansion_by_text = {}
    for query_id, text in queries.items():
        if query_id in expansions:
            expansion_by_text[text] = expansions[query_id]
    return expansion_by_text


query_expansions = load_query_expansions(QUERY_EXPANSION_PATH)
query_listings = load_query_expansions(LISTING_EXPANSION_PATH)


def build_query_text(query):
    if not USE_QUERY_EXPANSION:
        return query
    if query not in query_expansions:
        result = expand_queries_batch([("q", query)])
        query_expansions[query] = str(result.get("q", ""))
    return query + " " + query_expansions[query]


def build_listing_text(query):
    if query not in query_listings:
        result = expand_queries_listing_batch([("q", query)])
        query_listings[query] = str(result.get("q", ""))
    return query + " " + query_listings[query]


@app.get("/", include_in_schema=False)
def redirect_to_docs() -> RedirectResponse:
    """Redirects the root path to the Swagger UI."""
    return RedirectResponse(
        url=config["docs"]["swagger_ui"], status_code=status.HTTP_302_FOUND
    )


@app.get("/health", **config["endpoints"]["health"])
def test() -> PlainTextResponse:
    """Checks if the service is running."""
    return PlainTextResponse("Service is running!")


@app.get("/index", **config["endpoints"]["index"])
def index() -> PlainTextResponse:
    """Triggers (re)indexing of all documents."""
    if not es_client.ping():
        raise HTTPException(
            status_code=503,
            detail="Elasticsearch is not reachable. Check the URL in the environment variables.",
        )

    if not os.path.exists(ES_COLLECTION_PATH):
        raise HTTPException(
            status_code=404,
            detail="Collection file not found. Check the COLLECTION_PATH environment variable.",
        )

    if es_client.indices.exists(index=ES_INDEX_NAME):
        es_client.indices.delete(index=ES_INDEX_NAME)
    es_client.indices.create(
        index=ES_INDEX_NAME,
        mappings={
            "properties": {
                "title": {"type": "text"},
                "vector": {
                    "type": "dense_vector",
                    "dims": EMBEDDING_DIMS,
                    "similarity": "cosine",
                },
            }
        },
    )

    docs = read_collection(ES_COLLECTION_PATH)
    expansions = read_tsv(DOC_EXPANSION_PATH)

    for start in range(0, len(docs), 1000):
        chunk = docs[start:start + 1000]
        texts = []
        for doc_id, title, description in chunk:
            texts.append(build_doc_text(title, description, expansions.get(doc_id, "")))
        vectors = model.encode(texts, batch_size=BATCH_SIZE)

        actions = []
        for i in range(len(chunk)):
            actions.append({
                "_index": ES_INDEX_NAME,
                "_id": chunk[i][0],
                "title": chunk[i][1],
                "vector": vectors[i].tolist(),
            })
        helpers.bulk(es_client, actions)
        print(f"Indexed {start + len(chunk)} of {len(docs)} documents")

    es_client.indices.refresh(index=ES_INDEX_NAME)
    return PlainTextResponse(
        f"Indexed {len(docs)} documents.",
        status_code=status.HTTP_200_OK,
    )


@app.get("/ranking", **config["endpoints"]["ranking"])
def retrieve(
    query: Annotated[
        str,
        Query(min_length=1, description="Search query.", examples=["running shoes"]),
    ],
    b_online: Annotated[
        bool,
        Query(description="If true, return SERP for online search.", examples=[True]),
    ] = True,
) -> RetrievalResponse | RunRetrievalResponse:
    """Retrieves ranked results for a query."""
    if not es_client.ping():
        raise HTTPException(
            status_code=503,
            detail="Elasticsearch is not reachable. Check the URL in the environment variables.",
        )

    if not es_client.indices.exists(index=ES_INDEX_NAME):
        raise HTTPException(status_code=404, detail="Index not found.")

    query_text = build_query_text(query)
    query_vector = model.encode(QUERY_PROMPT + query_text).tolist()

    searches = [{
        "field": "vector",
        "query_vector": query_vector,
        "k": NUM_RESULTS,
        "num_candidates": 1000,
        "boost": 1 - LISTING_WEIGHT,
    }]
    if LISTING_WEIGHT > 0:
        listing_vector = model.encode(QUERY_PROMPT + build_listing_text(query)).tolist()
        searches.append({
            "field": "vector",
            "query_vector": listing_vector,
            "k": NUM_RESULTS,
            "num_candidates": 1000,
            "boost": LISTING_WEIGHT,
        })

    response = es_client.search(
        index=ES_INDEX_NAME,
        knn=searches,
        size=NUM_RESULTS,
        source=False,
    )

    hits = response["hits"]["hits"]
    if b_online:
        results = []
        for hit in hits:
            results.append(hit["_id"])
        return RetrievalResponse(itemlist=results, num_found=len(results))

    results = []
    for rank, hit in enumerate(hits, 1):
        results.append((hit["_id"], rank, hit["_score"]))
    return RunRetrievalResponse(doc_list=results)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
