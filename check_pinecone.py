from pinecone import Pinecone
import os
from dotenv import load_dotenv

load_dotenv()

pc = Pinecone(
    api_key=os.getenv("PINECONE_API_KEY")
)

details = pc.describe_index("it-support-knowledge")

print("Pinecone Index Details:")
print(details)
