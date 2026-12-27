
from pathlib import Path
from functools import lru_cache


BASE_DIR = Path(__file__).resolve().parent
VECTOR_STORE_DIR = BASE_DIR / "vector_store"


@lru_cache(maxsize=1)
def get_vector_store():
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_community.vectorstores import FAISS

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    return FAISS.load_local(
        str(VECTOR_STORE_DIR),
        embeddings,
        allow_dangerous_deserialization=True
    )


def retrieve_solutions(question):
    vector_store = get_vector_store()
    results = vector_store.similarity_search(question, k=2)

    return [
        {
            "content": document.page_content,
            "source": document.metadata.get(
                "source", "Knowledge Base"
            )
        }
        for document in results
    ]
