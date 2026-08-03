from dotenv import load_dotenv
import os

from elasticsearch import Elasticsearch, helpers, exceptions
from urllib.request import urlopen
import json

load_dotenv()

ES_URL = os.getenv("ES_URL", "https://localhost:9200")
ES_API_KEY = os.getenv("ES_API_KEY")

# Create the client instance
client = Elasticsearch(
    hosts=[ES_URL],
    api_key=ES_API_KEY,
    verify_certs=False,
    ssl_show_warn=False,
)

# print(client.info())

# Create the inference endpoint

INFERENCE_ID = "e5_multilingual_embeddings"

try:
    client.inference.get(inference_id=INFERENCE_ID)
    print(f"Inference endpoint '{INFERENCE_ID}' already exists.")
except exceptions.NotFoundError:
    client.inference.put(
        task_type="text_embedding",
        inference_id=INFERENCE_ID,
        body={
            "service": "elasticsearch",
            "service_settings": {
                "model_id": ".multilingual-e5-small",
                "num_allocations": 1,
                "num_threads": 1,
            },
        },
    )
    print(f"Inference endpoint '{INFERENCE_ID}' created.")


PIPELINE_ID = "e5_embeddings_pipeline"
INDEX_NAME = "e5-movie-embeddings"

# Create an ingest pipeline with an inference processor
try:
    client.ingest.get_pipeline(id=PIPELINE_ID)
    print(f"Pipeline '{PIPELINE_ID}' already exists.")
except exceptions.NotFoundError:
    client.ingest.put_pipeline(
        id=PIPELINE_ID,
        description="Ingest pipeline for multilingual-e5-small embeddings.",
        processors=[
            {
                "inference": {
                    "model_id": INFERENCE_ID,
                    "input_output": {
                        "input_field": "plot",
                        "output_field": "plot_embedding",
                    },
                }
            }
        ],
    )
    print(f"Pipeline '{PIPELINE_ID}' created.")

# Create an index with a dense vector field for the embeddings
client.indices.delete(index=INDEX_NAME, ignore_unavailable=True)
client.indices.create(
    index=INDEX_NAME,
    settings={"index": {"default_pipeline": PIPELINE_ID}},
    mappings={
        "properties": {
            "plot_embedding": {
                "type": "dense_vector",
                "dims": 384,
                "similarity": "cosine",
            },
            "plot": {"type": "text"},
        }
    },
)

# Insert documents into the index using the ingest pipeline
with open("movies.json", "r") as f:
    data_json = json.load(f)

documents = [{"_index": INDEX_NAME, "_source": doc} for doc in data_json]

helpers.bulk(client, documents)

client.indices.refresh(index=INDEX_NAME)
print(f"Done indexing and refreshing '{INDEX_NAME}'.\n")

# Semantic search using the inference endpoint
response = client.search(
    index=INDEX_NAME,
    size=3,
    knn={
        "field": "plot_embedding",
        "query_vector_builder": {
            "text_embedding": {
                "model_id": INFERENCE_ID,
                "model_text": "Fighting movie",
            }
        },
        "k": 10,
        "num_candidates": 100,
    },
)

for hit in response["hits"]["hits"]:
    doc_id = hit["_id"]
    score = hit["_score"]
    title = hit["_source"]["title"]
    plot = hit["_source"]["plot"]
    print(f"Score: {score}\nTitle: {title}\nPlot: {plot}\n")