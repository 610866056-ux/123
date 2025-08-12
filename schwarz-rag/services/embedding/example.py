from embed_model import get_embedding_model
from load_document import load_and_chunk_documents
from vector_store import get_vector_store
from retriever import retriever_prompt


# 1. load embedding model
embedding = get_embedding_model()
# 2. load the source path
sources = [
        "https://lilianweng.github.io/posts/2023-06-23-agent/",
        # "some_file.pdf",
        # "example.md"
    ]
# 3. load_and_chunk_documents
all_splits = load_and_chunk_documents(sources)
# 4. Store the Vector dataset
vector_store, sources = get_vector_store(all_splits, embedding, store_name="my_test_collection")
print(f"Loaded vector store with existing sources: {sources}")
# 5. retriever prompt
query = 'what is the llm?'
rag_prompt = retriever_prompt(query, vector_store, 2)
print(rag_prompt)
