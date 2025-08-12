import argparse
from services.embedding.embed_model import get_embedding_model
from services.embedding.vector_store import initialize_vector_store
from services.retriever.retriever import retrieve


def main():
    parser = argparse.ArgumentParser(description="Query documents from the vector database")
    parser.add_argument("query", help="The query text to search for")
    parser.add_argument("--user", default="12", help="User ID for the vector store")
    parser.add_argument("--store", default="embedded", help="Vector store name")
    parser.add_argument("--k", type=int, default=3, help="Number of results to retrieve")
    args = parser.parse_args()

    embeddings = get_embedding_model()
    vector_store = initialize_vector_store(embeddings, username=args.user, store_name=args.store)
    results = retrieve(args.query, vector_store, args.k)
    print(results)


if __name__ == "__main__":
    main()
