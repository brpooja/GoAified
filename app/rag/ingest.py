
from pathlib import Path

import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer


# Project directories
BASE_DIR = Path(__file__).resolve().parents[2]
POLICY_DIR = BASE_DIR / "data" / "policies"
CHROMA_DIR = BASE_DIR / "chroma_db"

# Initialize ChromaDB
client = chromadb.PersistentClient(path=str(CHROMA_DIR))

collection = client.get_or_create_collection(
    name="goaified_policies",
    metadata={"hnsw:space": "cosine"}
)

# Load embedding model
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


def extract_pdf_text(pdf_path: Path) -> str:
    """Extract text from a PDF file."""
    reader = PdfReader(str(pdf_path))

    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if text.strip():
            pages.append(text)

    return "\n".join(pages)


def split_text(text: str, chunk_size: int = 250, overlap: int = 40):
    """Split text into overlapping chunks."""
    words = text.split()
    chunks = []

    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def ingest_policies():
    """Read policy PDFs and store their chunks in ChromaDB."""
    pdf_files = list(POLICY_DIR.glob("*.pdf"))

    if not pdf_files:
        print(f"No PDF files found in: {POLICY_DIR}")
        return

    total_chunks = 0

    for pdf_path in pdf_files:
        print(f"Processing: {pdf_path.name}")

        text = extract_pdf_text(pdf_path)

        if not text.strip():
            print(f"No extractable text in {pdf_path.name}")
            continue

        chunks = split_text(text)

        embeddings = embedding_model.encode(chunks).tolist()

        ids = [
            f"{pdf_path.stem}_{i}"
            for i in range(len(chunks))
        ]

        metadatas = [
            {
                "source": pdf_path.name,
                "chunk": i
            }
            for i in range(len(chunks))
        ]

        collection.upsert(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )

        total_chunks += len(chunks)
        print(f"Stored {len(chunks)} chunks from {pdf_path.name}")

    print(f"\nIngestion complete. Total chunks: {total_chunks}")


if __name__ == "__main__":
    ingest_policies()
