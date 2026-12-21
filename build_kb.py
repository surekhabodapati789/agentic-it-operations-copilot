from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

import httpx
from qdrant_client import QdrantClient, models


ROOT = Path(__file__).resolve().parent

DOCS_PATH = ROOT / "docs"
DB_PATH = ROOT / "data" / "vector_store"

COLLECTION = "it_runbooks"


def build_knowledge_base():

    files = sorted(DOCS_PATH.glob("*.md"))

    if not files:
        raise RuntimeError("No documents found")

    documents = [
        file.read_text(encoding="utf-8")
        for file in files
    ]

    response = httpx.post(
        "http://localhost:11434/api/embed",
        json={
            "model": "nomic-embed-text:latest",
            "input": [
                f"search_document: {doc}"
                for doc in documents
            ],
            "keep_alive": 0
        },
        timeout=120.0
    )

    response.raise_for_status()

    embeddings = response.json()["embeddings"]

    client = QdrantClient(path=str(DB_PATH))

    try:

        if not client.collection_exists(COLLECTION):

            client.create_collection(
                collection_name=COLLECTION,
                vectors_config=models.VectorParams(
                    size=len(embeddings[0]),
                    distance=models.Distance.COSINE
                )
            )

        points = [
            models.PointStruct(
                id=str(uuid5(NAMESPACE_URL, file.name)),
                vector=embedding,
                payload={
                    "source": file.name,
                    "content": document
                }
            )
            for file, document, embedding in zip(
                files, documents, embeddings
            )
        ]

        client.upsert(
            collection_name=COLLECTION,
            points=points
        )

        print("Documents indexed:", len(points))
        print("Embedding dimensions:", len(embeddings[0]))
        print("Knowledge base created successfully")

    finally:
        client.close()


if __name__ == "__main__":
    build_knowledge_base()