
from pathlib import Path

from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

BASE_DIR = Path(__file__).resolve().parent
DOCUMENTS_DIR = BASE_DIR / "documents"
VECTOR_STORE_DIR = BASE_DIR / "vector_store"

documents = []

# Load text and PDF documents
for file_path in DOCUMENTS_DIR.iterdir():
    if file_path.suffix.lower() == ".txt":
        loader = TextLoader(str(file_path), encoding="utf-8")
        documents.extend(loader.load())

    elif file_path.suffix.lower() == ".pdf":
        loader = PyPDFLoader(str(file_path))
        documents.extend(loader.load())

if not documents:
    raise ValueError("No documents found in the documents folder.")

# Split documents into smaller chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=700,
    chunk_overlap=100
)

chunks = text_splitter.split_documents(documents)

# Load local embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# Create FAISS vector database
vector_store = FAISS.from_documents(chunks, embeddings)

# Save the vector database
vector_store.save_local(str(VECTOR_STORE_DIR))

print("Knowledge base created successfully!")
print("Documents loaded:", len(documents))
print("Text chunks created:", len(chunks))
print("Vector database saved:", VECTOR_STORE_DIR)