
import re
from pathlib import Path


# Knowledge base directory
KNOWLEDGE_BASE_DIR = Path("data/knowledge_base")

# Text chunking configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150


def load_documents(directory: Path):
    """
    Load Markdown and text documents from the knowledge base.

    Returns:
        List of dictionaries containing document text and metadata.
    """

    if not directory.exists():
        raise FileNotFoundError(
            f"Knowledge base directory not found: {directory}"
        )

    documents = []

    supported_extensions = {".md", ".txt"}

    for file_path in sorted(directory.rglob("*")):

        if (
            file_path.is_file()
            and file_path.suffix.lower() in supported_extensions
        ):

            try:
                content = file_path.read_text(encoding="utf-8").strip()

                if content:
                    documents.append({
                        "content": content,
                        "source": file_path.name
                    })

            except UnicodeDecodeError:
                print(f"Skipping unreadable file: {file_path}")

    return documents


def split_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP
):
    """
    Split text into overlapping chunks.

    Attempts to preserve paragraph boundaries.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be non-negative and smaller than chunk size."
        )

    text = re.sub(r"\n{3,}", "\n\n", text.strip())

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(start + chunk_size, text_length)

        if end < text_length:

            # Prefer a paragraph boundary
            boundary = text.rfind(
                "\n",
                start + int(chunk_size * 0.7),
                end
            )

            # Otherwise, prefer a word boundary
            if boundary == -1:
                boundary = text.rfind(
                    " ",
                    start + int(chunk_size * 0.7),
                    end
                )

            if boundary != -1:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        # Move forward while preserving overlap
        start = max(end - chunk_overlap, start + 1)

    return chunks


def process_documents(directory: Path = KNOWLEDGE_BASE_DIR):
    """
    Load documents and convert them into chunks.

    Returns:
        List of chunks with source and chunk metadata.
    """

    documents = load_documents(directory)

    processed_chunks = []

    for document in documents:

        chunks = split_text(document["content"])

        for index, chunk in enumerate(chunks):

            processed_chunks.append({
                "content": chunk,
                "metadata": {
                    "source": document["source"],
                    "chunk_index": index,
                    "total_chunks": len(chunks)
                }
            })

    return processed_chunks


if __name__ == "__main__":

    chunks = process_documents()

    print("\n========== DOCUMENT PROCESSING SUMMARY ==========")

    print("Knowledge Base Directory:", KNOWLEDGE_BASE_DIR)
    print("Total Chunks:", len(chunks))

    if chunks:

        sources = sorted({
            chunk["metadata"]["source"]
            for chunk in chunks
        })

        print("Total Documents:", len(sources))

        for source in sources:
            source_chunks = [
                chunk for chunk in chunks
                if chunk["metadata"]["source"] == source
            ]

            print(f"\nDocument: {source}")
            print("Chunks:", len(source_chunks))

        print("\n========== SAMPLE CHUNK ==========\n")
        print(chunks[0]["content"])

        print("\n========== SAMPLE METADATA ==========")
        print(chunks[0]["metadata"])

    else:
        print("No supported documents found in the knowledge base.")
