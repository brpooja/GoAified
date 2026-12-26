
from app.rag.ingest import collection, embedding_model


def retrieve_documents(query: str, top_k: int = 3):
    """
    Retrieve the most relevant policy chunks
    from ChromaDB based on a user query.
    """

    if not query or not query.strip():
        return []

    # Convert user query into an embedding
    query_embedding = embedding_model.encode(
        query
    ).tolist()

    # Search ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    retrieved_documents = []

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    for document, metadata, distance in zip(
        documents, metadatas, distances
    ):
        retrieved_documents.append({
            "content": document,
            "source": metadata.get("source", "Unknown"),
            "chunk": metadata.get("chunk", -1),
            "distance": distance
        })

    return retrieved_documents


if __name__ == "__main__":

    question = "How should employees request leave?"

    results = retrieve_documents(question)

    print("\nUser Question:", question)
    print("\nRetrieved Policy Information:\n")

    for result in results:
        print("Source:", result["source"])
        print("Chunk:", result["chunk"])
        print("Distance:", round(result["distance"], 4))
        print("Content:", result["content"])
        print("-" * 60)

if __name__ == "__main__":

    questions = [
        "How should employees request leave?",
        "Does GoAified provide maternity leave?",
        "What is the company's pet insurance policy?"
    ]

    for question in questions:

        print("\nQuestion:", question)

        results = retrieve_documents(question, top_k=3)

        for result in results:
            print("Source:", result["source"])
            print("Distance:", round(result["distance"], 4))
            print("Content:", result["content"][:150])