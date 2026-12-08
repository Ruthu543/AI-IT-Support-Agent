
import os
from dotenv import load_dotenv
from pinecone import Pinecone

from src.document_processor import process_documents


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

# Connect to existing index
index = pc.index(INDEX_NAME)


def upload_documents():
    """Process knowledge-base documents and upload chunks to Pinecone."""

    # Step 1: Process documents
    chunks = process_documents()

    if not chunks:
        print("No document chunks found.")
        return

    # Step 2: Prepare Pinecone records
    records = []

    for chunk in chunks:

        metadata = chunk["metadata"]

        record = {
            "_id": f'{metadata["source"]}_{metadata["chunk_index"]}',
            "chunk_text": chunk["content"],
            "title": metadata["source"],
            "source": metadata["source"],
            "chunk_index": metadata["chunk_index"]
        }

        records.append(record)

    # Step 3: Upload records
    response = index.documents.upsert(
        namespace=NAMESPACE,
        documents=records
    )

    print("\n========== PINECONE UPLOAD SUMMARY ==========")
    print("Index:", INDEX_NAME)
    print("Namespace:", NAMESPACE)
    print("Total chunks processed:", len(chunks))
    print("Upload response:", response)


if __name__ == "__main__":
    upload_documents()
