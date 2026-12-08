
from dotenv import load_dotenv
from pinecone import Pinecone, EmbedQuery
import os


# Load environment variables
load_dotenv()

# Pinecone configuration
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = "it-support-knowledge"
NAMESPACE = "it-support-kb"

if not PINECONE_API_KEY:
    raise ValueError("PINECONE_API_KEY not found in .env file")


# Initialize Pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)

# Connect to index
index = pc.Index(INDEX_NAME)


def retrieve_documents(query: str, top_k: int = 3):
    """
    Retrieve relevant troubleshooting documents
    using Pinecone semantic search.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    response = index.documents.search(
        namespace=NAMESPACE,
        top_k=top_k,
        score_by=[
            EmbedQuery(
                field="chunk_text",
                query=query
            )
        ],
        include_fields=[
            "chunk_text",
            "title",
            "source",
            "chunk_index"
        ]
    )

    retrieved_chunks = []

    for match in response.matches:

        retrieved_chunks.append({
            "id": match.id,
            "score": match.score,
            "content": match.chunk_text,
            "source": match.source,
            "title": match.title,
            "chunk_index": match.chunk_index
        })

    return retrieved_chunks


if __name__ == "__main__":

    test_query = (
        "Authentication service is down. "
        "How can I diagnose and resolve this issue?"
    )

    results = retrieve_documents(test_query)

    print("\n========== SEMANTIC SEARCH RESULTS ==========")
    print("Query:", test_query)
    print("Retrieved chunks:", len(results))

    for index_number, result in enumerate(results, start=1):

        print(f"\n---------- RESULT {index_number} ----------")
        print("Source:", result["source"])
        print("Chunk:", result["chunk_index"])
        print("Similarity score:", result["score"])
        print("\nContent:")
        print(result["content"])
