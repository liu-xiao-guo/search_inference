Elasticsearch Inference & Semantic Search Example
===================================================

Overview
--------
This project demonstrates how to use Elasticsearch's built-in inference
capabilities to generate dense vector embeddings and perform semantic
(k-nearest neighbor) search over a movie dataset.

It uses the multilingual-e5-small model hosted within Elasticsearch to
embed movie plot descriptions, then queries those embeddings using a
natural-language search phrase.

How It Works
------------
1. Creates an Elasticsearch inference endpoint backed by the
   .multilingual-e5-small model.
2. Creates an ingest pipeline that automatically generates embeddings
   for the "plot" field of each indexed document.
3. Creates an index with a dense_vector mapping (384 dimensions, cosine
   similarity) and sets the ingest pipeline as the default.
4. Bulk-indexes movie documents from movies.json, letting the pipeline
   generate embeddings on the fly.
5. Runs a kNN semantic search query and prints the top matching movies.

Requirements
------------
- Python 3.9+
- A running Elasticsearch instance (8.x or later) with the
  .multilingual-e5-small ML model deployed
- The following environment variables (set in a .env file or shell):
    ES_URL      - Elasticsearch URL (default: https://localhost:9200)
    ES_API_KEY  - Elasticsearch API key for authentication

Install dependencies:

    pip install elasticsearch python-dotenv

Usage
-----
    python search_inference.py

The script will:
  - Create (or reuse) the inference endpoint and ingest pipeline
  - Delete and recreate the index
  - Index all movies from movies.json
  - Print the top 3 semantically similar results for "Fighting movie"

Files
-----
  search_inference.py  - Main script
  movies.json          - Sample movie dataset (title + plot fields)
  requirements.txt     - Full Python dependency list

License
-------
Copyright 2026 Elastic N.V.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
implied. See the License for the specific language governing
permissions and limitations under the License.
